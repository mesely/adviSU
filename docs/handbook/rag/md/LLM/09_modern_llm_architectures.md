---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 9 — Modern LLM Mimarileri"
language: tr
source: LLM/09_modern_llm_architectures.md
covers:
  - "2017 \"vanilla\" Transformer'dan Llama / DeepSeek / Qwen'e: evrimi yönlendiren 4 tasarım baskısı"
  - "KV cache ve attention varyantları: MHA, MQA, GQA, MLA (KV cache boyutu hesabıyla)"
  - "Modern blok bileşenleri: RMSNorm, SwiGLU, pre-norm, RoPE (Llama referans koduyla)"
  - "Tokenizer fertility ve Türkçe; Mixture of Experts; DeepSeek-V4'ün CSA/HCA'sı; Mamba/SSM ve hybrid'ler; reasoning modelleri"
  - "Mimarileri koda dökmek (kompakt notlar + analiz soruları); Araya Pratik 8 (cevap anahtarlı)"
sections:
  - {line: 41, title: "9.1 Neden yeni mimariler?"}
  - {line: 55, title: "9.2 Vanilla Transformer bloğu (hatırlatma)"}
  - {line: 61, title: "9.3 KV Cache"}
  - {line: 95, title: "9.4 Attention varyantları: MHA, MQA, GQA, MLA"}
  - {line: 157, title: "9.5 Modern blok bileşenleri"}
  - {line: 310, title: "9.6 Tokenizer Fertility ve Türkçe"}
  - {line: 333, title: "9.7 Mixture of Experts (MoE)"}
  - {line: 353, title: "9.8 DeepSeek-V4 ve ultra-uzun bağlam"}
  - {line: 359, title: "9.9 Transformers'ın ötesi: Mamba ve SSM"}
  - {line: 371, title: "9.10 Reasoning modelleri (o1, R1)"}
  - {line: 380, title: "9.11 Modern LLM mimarilerini koda dökmek (kompakt notlar)"}
  - {line: 461, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 471, title: "Endüstride"}
  - {line: 478, title: "Pratik"}
  - {line: 573, title: "Kaynaklar"}
---

## Ünite 9 — Modern LLM Mimarileri

**Bu bölümde:**

- 2017 "vanilla" Transformer'dan Llama / DeepSeek / Qwen'e: evrimi yönlendiren 4 tasarım baskısı
- KV cache ve attention varyantları: MHA, MQA, GQA, MLA (KV cache boyutu hesabıyla)
- Modern blok bileşenleri: RMSNorm, SwiGLU, pre-norm, RoPE (Llama referans koduyla)
- Tokenizer fertility ve Türkçe; Mixture of Experts; DeepSeek-V4'ün CSA/HCA'sı; Mamba/SSM ve hybrid'ler; reasoning modelleri
- Mimarileri koda dökmek (kompakt notlar + analiz soruları); Araya Pratik 8 (cevap anahtarlı)

### 9.1 Neden yeni mimariler?

- Modern LLM mimarileri, 2017'deki orijinal Transformer tasarımından (**vanilla GPT**) günümüzün devasa açık kaynaklı modellerine (**Llama, DeepSeek, Qwen**) uzanan büyük bir evrimi temsil eder.
- Bu evrim **kozmetik değil**; compute efficiency, kapasite/FLOPs, uzun bağlam (**long context**) ve **memory bandwidth** gibi somut tasarım baskılarına birer çözüm olarak gelişmiştir.

![Vanilla Transformer decoder'ı etrafındaki 4 baskı: 1) Inference cost (KV cache, decode latency) → MQA, GQA, MLA, FlashAttention; 2) Capacity/FLOPs (sabit compute'la daha çok parametre) → MoE; 3) Long context (kitaplar, kod tabanları, agent döngüleri) → RoPE, YaRN, MLA, sparse attention; 4) Stability (derinlik/ölçekte loss spike'ları) → pre-norm, RMSNorm, SwiGLU](../../../LLM/fig/p083_0.png)

| Baskı | Problem | Çözümler |
|---|---|---|
| 1 · Inference cost | KV cache boyutu, decode gecikmesi | MQA, GQA, MLA, FlashAttention |
| 2 · Capacity / FLOPs | Daha çok parametre, sabit compute | Mixture of Experts |
| 3 · Long context | Kitaplar, kod tabanları, agentic döngüler | RoPE, YaRN, MLA, sparse attention |
| 4 · Stability | Derinlik/ölçekte loss spike'ları | Pre-norm, RMSNorm, SwiGLU |

### 9.2 Vanilla Transformer bloğu (hatırlatma)

- İki ana bileşen: **Self-attention** (iletişim katmanı) ve **FFN** (hesaplama/bilgi katmanı). Modern modellerde bu bloklar **30 ile 80+** kez üst üste dizilerek devasa parametreli yapılar oluşur.
- **FFN neden hayati?** Attention "bağlama bak" (**look at context**) komutuysa, FFN "bilgiyi getir" (**look up knowledge**) komutudur. Modelin **parametric memory** yükünün büyük çoğunluğu FFN ağırlıklarında saklanır: bir kelimeyi tahmin ederken anlamsal ilişkiyi attention çözer, o kelimeyle ilgili tarihsel gerçekler ise FFN katmanında kodlanmıştır (Geva et al., 2021; Ünite 3.5).
- **Causal masking**, metin üreten (decoder-only) modelleri BERT gibi anlama odaklı (encoder) modellerden ayıran temel farktır: attention skor matrisinin **üst üçgeni** $-\infty$ yapılır; model sadece geçmişe bakabilir (Ünite 5.5).

### 9.3 KV Cache

- Metin üretimi sırasında her yeni token için tüm geçmişi tekrar hesaplamak yerine, önceki token'ların **Key** ve **Value** vektörleri bellekte saklanır (**cache**). Geçmiş token'ların K/V'si değişmez, çünkü causal mask yüzünden gelecekteki token'lardan etkilenmezler.

![KV cache: cache olmadan her adımda tüm önceki token'lar yeniden hesaplanır; cache ile önceki K, V salt-okunur okunur ve sadece yeni token hesaplanır. Yeni problem: KV cache = 2 × n_layers × n_heads × d_head × seq_len × batch × bytes, bağlamla doğrusal büyür.](../../../LLM/fig/p084_0.png)

| | Her adımda yeni hesaplanan token | Her adımdaki attention okuması |
|---|---|---|
| Cache yok | Tüm $n$ token baştan (projeksiyon + FFN: $O(n)$, attention: $O(n^2)$) | — |
| KV cache var | Sadece **1 yeni** token (projeksiyon + FFN: $O(1)$) | Cache'teki $n$ K/V okunur: $O(n)$ |

- Yani cache ile adım başına **yeni hesaplama** sabit kalır; ama yeni token yine de tüm geçmişe attend ettiği için attention okuması bağlamla doğrusal büyür. Darboğaz artık compute değil, bu cache'i bellekten okumaktır (Ünite 10).

**Yeni problem: KV cache'in boyutu**

$$
\text{KV cache (byte)} = 2 \times n_{\text{layers}} \times n_{\text{kv\_heads}} \times d_{\text{head}} \times \text{seq\_len} \times \text{batch} \times \text{bytes/eleman}
$$

- Baştaki 2: K ve V. MHA'da $n_{\text{kv\_heads}} = n_{\text{heads}}$.
- Örnek (Llama-3-8B benzeri: 32 layer, 8 KV head, $d_{\text{head}} = 128$, bf16 = 2 byte): token başına $2 \times 32 \times 8 \times 128 \times 2 = 131{,}072$ byte = **128 KiB**. 8,192 token'lık tek bir dizi için **1 GiB**. Aynı model 32 KV head'li MHA olsaydı **4 GiB** olurdu.

```python
def kv_cache_bytes(n_layers, n_kv_heads, d_head, seq_len, batch=1, bytes_per=2):
    return 2 * n_layers * n_kv_heads * d_head * seq_len * batch * bytes_per

gib = 1024 ** 3
print(kv_cache_bytes(32, 8, 128, 8192) / gib)    # GQA (8 KV head): 1.0
print(kv_cache_bytes(32, 32, 128, 8192) / gib)   # MHA (32 KV head): 4.0
print(kv_cache_bytes(32, 1, 128, 8192) / gib)    # MQA (1 KV head):  0.125
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 9.4 Attention varyantları: MHA, MQA, GQA, MLA

![MHA: 8 query, 8 key, 8 value head (KV cache 8×, en iyi kalite, en çok bellek). GQA: 8 query, 2 K/V (her grupta 4 head; kalite ≈ MHA, 4× daha az bellek). MQA: 8 query, 1 K/V (en küçük, ölçekte kalite düşer).](../../../LLM/fig/p085_0.png)

- **Multi-Head Attention (MHA):** Orijinal tasarım; her kafanın kendi Q, K, V matrisi vardır. En yüksek ifade gücünü sunar ama KV cache maliyeti çok yüksektir.
- **Multi-Query Attention (MQA):** Radikal bir basitleştirme; tüm kafalar **tek bir K ve V** setini paylaşır (Shazeer, 2019). KV cache, kafa sayısı kadar küçülür (tipik olarak 16×–64×); ancak model kalitesi, özellikle büyük ölçeklerde hissedilir şekilde azalır.
- **Grouped-Query Attention (GQA):** "Altın orta yol" (**Goldilocks compromise**). Kafalar gruplara ayrılır, her grup kendi K/V setini paylaşır (Ainslie et al., 2023). MHA kalitesini MQA verimliliğiyle birleştirir; Llama-2 70B ve Llama-3 gibi modern modellerin standart tercihidir.
- **Multi-Head Latent Attention (MLA):** DeepSeek-V2/V3 ile tanıtıldı. K ve V vektörlerini doğrudan saklamak yerine onları düşük boyutlu bir **latent vector**'e sıkıştırarak saklar ve attention anında tekrar genişletir (up-project). Bellekten büyük tasarruf ederken kaliteden ödün vermez; DeepSeek-V2 paper'ı MHA'dan bile iyi sonuç raporlar (DeepSeek-AI, 2024).

DeepSeek-V2 paper'ındaki figür dört varyantı yan yana koyar; taralı kutular inference'ta **cache'lenen** şeydir. MHA'da her head'in K ve V'si, GQA'da grup başına bir K/V, MQA'da tek bir K/V cache'lenir. MLA'da ise K ve V'nin kendisi değil, tek bir **compressed latent KV** vektörü cache'lenir; tüm head'lerin K/V'leri attention anında bu latent'ten projection ile geri üretilir. Yukarıdaki slayt figüründeki üç varyanta dördüncüsünü ekler.

![MHA, GQA, MQA ve MLA karşılaştırması: taralı kutular inference sırasında cache'lenen vektörler; MLA'da yalnızca sıkıştırılmış latent KV cache'leniyor ve K/V'ler projection ile elde ediliyor.](../../../LLM/fig/paper_deepseekai2024_fig3.png)

> Figür: DeepSeek-AI (2024), *DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model*, Figure 3 — [arXiv:2405.04434](https://arxiv.org/abs/2405.04434)

| Varyant | K/V head sayısı | KV cache | Kalite |
|---|---|---|---|
| MHA | $h$ | $h$ birim | En iyi |
| GQA | $g$ ($1 < g < h$) | $g$ birim | ≈ MHA |
| MQA | 1 | 1 birim | Ölçekte düşer |
| MLA | Sıkıştırılmış latent | Çok küçük | ≈ MHA veya daha iyi |

GQA'nın kodda nasıl uygulandığı: K/V head'leri, query head sayısına ulaşana kadar **tekrarlanır** (`n_rep = n_heads // n_kv_heads`). Llama referans implementasyonu:

```python
def repeat_kv(x: torch.Tensor, n_rep: int) -> torch.Tensor:
    """torch.repeat_interleave(x, dim=2, repeats=n_rep)"""
    bs, slen, n_kv_heads, head_dim = x.shape
    if n_rep == 1:
        return x
    return (
        x[:, :, :, None, :]
        .expand(bs, slen, n_kv_heads, n_rep, head_dim)
        .reshape(bs, slen, n_kv_heads * n_rep, head_dim)
    )
```

> Kaynak: [meta-llama/llama — llama/model.py, `repeat_kv`](https://github.com/meta-llama/llama/blob/689c7f261b9c5514636ecc3c5fefefcbb3e6eed7/llama/model.py#L164-L173) — `llama/model.py`, satır 164–173

Aynı dosyadaki attention forward'ının KV cache + GQA kısmı (RoPE → cache'e yaz → cache'ten oku → K/V'yi tekrarla):

```python
        xq, xk = apply_rotary_emb(xq, xk, freqs_cis=freqs_cis)

        self.cache_k = self.cache_k.to(xq)
        self.cache_v = self.cache_v.to(xq)

        self.cache_k[:bsz, start_pos : start_pos + seqlen] = xk
        self.cache_v[:bsz, start_pos : start_pos + seqlen] = xv

        keys = self.cache_k[:bsz, : start_pos + seqlen]
        values = self.cache_v[:bsz, : start_pos + seqlen]

        # repeat k/v heads if n_kv_heads < n_heads
        keys = repeat_kv(keys, self.n_rep)  # (bs, cache_len + seqlen, n_local_heads, head_dim)
        values = repeat_kv(values, self.n_rep)  # (bs, cache_len + seqlen, n_local_heads, head_dim)
```

> Kaynak: [meta-llama/llama — llama/model.py, `Attention.forward`](https://github.com/meta-llama/llama/blob/689c7f261b9c5514636ecc3c5fefefcbb3e6eed7/llama/model.py#L280-L293) — `llama/model.py`, satır 280–293. Dikkat: `xv`'ye RoPE uygulanmıyor.

PyTorch'un `scaled_dot_product_attention`'ı GQA'yı doğrudan destekler (`enable_gqa=True`, PyTorch 2.5+); bu durumda `repeat_kv`'ye gerek kalmaz.

### 9.5 Modern blok bileşenleri

![Vanilla (2017): Self-Attention (MHA) → Add & LayerNorm → FFN (Linear → ReLU → Linear) → Add & LayerNorm; post-norm. Llama-style (2024+): RMSNorm → Self-Attention (GQA + RoPE) → residual → RMSNorm → FFN (SwiGLU) → residual; pre-norm.](../../../LLM/fig/p085_1.png)

| | Vanilla (2017) | Llama-style (2024+) |
|---|---|---|
| Norm yeri | Post-norm (sublayer'dan sonra) | **Pre-norm** (sublayer'dan önce) |
| Norm tipi | LayerNorm | **RMSNorm** |
| Attention | MHA | **GQA** + **RoPE** |
| FFN aktivasyonu | ReLU / GELU | **SwiGLU** |
| Pozisyon | Mutlak (sinüs veya öğrenilen) | **RoPE** (attention içinde) |

#### RMSNorm

- LayerNorm'un aksine ortalamayı çıkarmaz (**re-centering yok**), sadece RMS'e böler ve ölçekler (Zhang & Sennrich, 2019):

$$
\text{RMSNorm}(\mathbf{x}) = \frac{\mathbf{x}}{\sqrt{\frac{1}{d}\sum_{i=1}^{d} x_i^2 + \epsilon}} \odot \mathbf{g}
$$

  - $\mathbf{g}$: öğrenilen ölçek (weight); bias yok. $\epsilon$: sıfıra bölmeyi önleyen küçük sabit.
- Ortalama hesabı ve çıkarma işlemi olmadığı için LayerNorm'dan daha hızlıdır; paper modele göre **%7–%64** arası hızlanma raporlar (notlardaki "~%10" tipik bir değer). Kalite pratikte aynıdır.

```python
class RMSNorm(torch.nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def _norm(self, x):
        return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + self.eps)

    def forward(self, x):
        output = self._norm(x.float()).type_as(x)
        return output * self.weight
```

> Kaynak: [meta-llama/llama — llama/model.py, `RMSNorm`](https://github.com/meta-llama/llama/blob/689c7f261b9c5514636ecc3c5fefefcbb3e6eed7/llama/model.py#L34-L77) — `llama/model.py`, satır 34–77 (uyarlanmıştır: docstring'ler çıkarıldı). PyTorch'ta hazır hâli: `torch.nn.RMSNorm` (2.4+).

#### SwiGLU

- ReLU veya GELU'ya göre, özellikleri seçici olarak **bastırma (suppress)** veya **yükseltme (amplify)** yeteneğine sahip, daha güçlü bir **gated** aktivasyondur (Shazeer, 2020). Klasik 2 matrisli FFN yerine **3 matrisli** yapı:

$$
\text{FFN}_{\text{SwiGLU}}(\mathbf{x}) = W_2\left(\text{SiLU}(W_1 \mathbf{x}) \odot W_3 \mathbf{x}\right),
\qquad
\text{SiLU}(z) = z \cdot \sigma(z)
$$

  - $W_1$: gate yolu, $W_3$: up-projection, $W_2$: down-projection; $\odot$: eleman bazında çarpım.
- Parametre sayısını sabit tutmak için hidden boyut $4d$ yerine $\frac{2}{3} \cdot 4d$ alınır (aşağıdaki kodda `int(2 * hidden_dim / 3)`).

```python
        hidden_dim = int(2 * hidden_dim / 3)
        # custom dim factor multiplier
        if ffn_dim_multiplier is not None:
            hidden_dim = int(ffn_dim_multiplier * hidden_dim)
        hidden_dim = multiple_of * ((hidden_dim + multiple_of - 1) // multiple_of)
        # ... w1, w2, w3 tanımları (ColumnParallelLinear / RowParallelLinear) ...

    def forward(self, x):
        return self.w2(F.silu(self.w1(x)) * self.w3(x))
```

> Kaynak: [meta-llama/llama — llama/model.py, `FeedForward`](https://github.com/meta-llama/llama/blob/689c7f261b9c5514636ecc3c5fefefcbb3e6eed7/llama/model.py#L307-L348) — `llama/model.py`, satır 307–348 (uyarlanmıştır: paralel linear katman tanımları bir yorum satırıyla özetlendi)

#### Pre-norm

- Normalizasyon sublayer'dan **sonra** değil **önce** uygulanır: $\mathbf{h} = \mathbf{x} + \text{Attn}(\text{Norm}(\mathbf{x}))$. Residual yol normalize edilmeden "temiz" aktığı için gradient'ler derinlikte daha iyi akar; çok derin modeller (**many layers**) daha stabil eğitilir (Xiong et al., 2020).

```python
        h = x + self.attention(
            self.attention_norm(x), start_pos, freqs_cis, mask
        )
        out = h + self.feed_forward(self.ffn_norm(h))
        return out
```

> Kaynak: [meta-llama/llama — llama/model.py, `TransformerBlock.forward`](https://github.com/meta-llama/llama/blob/689c7f261b9c5514636ecc3c5fefefcbb3e6eed7/llama/model.py#L406-L410) — `llama/model.py`, satır 406–410

#### Rotary Position Embedding (RoPE)

- Mutlak pozisyonlar yerine token'lar arasındaki **relative distance** bilgisini **açısal rotasyonlar** kullanarak kodlar (Su et al., 2021).
- Q ve K vektörlerinin boyutları ikili çiftlere ayrılır; $m$. pozisyondaki token'ın her çifti $m\theta_i$ açısıyla döndürülür:

$$
R_{m}\begin{pmatrix} q_{2i} \\ q_{2i+1} \end{pmatrix} =
\begin{pmatrix} \cos m\theta_i & -\sin m\theta_i \\ \sin m\theta_i & \cos m\theta_i \end{pmatrix}
\begin{pmatrix} q_{2i} \\ q_{2i+1} \end{pmatrix},
\qquad \theta_i = 10000^{-2i/d}
$$

- Kritik özellik: döndürülmüş vektörlerin iç çarpımı sadece **pozisyon farkına** bağlıdır:

$$
\langle R_m \mathbf{q},\ R_n \mathbf{k} \rangle = \langle \mathbf{q},\ R_{n-m}\, \mathbf{k} \rangle
$$

![RoPE: her token'ın Q ve K vektör çifti, pozisyonuyla orantılı bir açıyla döner (m=1: 0°, m=2: 45°, m=3: 90°, m=4: 135°). Dönüşten sonra Q_m · K_n sadece açı farkına (m − n) bağlıdır.](../../../LLM/fig/p086_0.png)

RoFormer paper'ının kendi çizimi aynı fikri $d$ boyutlu vektörün tamamı için gösterir: üstteki kutuda tek bir boyut çifti $(x_1, x_2)$, pozisyon $m$ ile sabit $\theta_1$'in çarpımı kadar ($m\theta_1$) döndürülüyor; alttaki kutuda "Enhanced Transformer with Rotary Position Embedding" cümlesinin her token'ının Query/Key vektörü $d/2$ çifte bölünüyor, her çift kendi frekansı $\theta_1 \dots \theta_{d/2}$ ve token'ın pozisyonu (1–6) ile döndürülerek pozisyon kodlanmış Query/Key elde ediliyor.

![RoPE implementasyonu: (üst) d = 2 için Query/Key çiftinin m·θ₁ açısıyla döndürülmesi; (alt) cümledeki her token'ın Query/Key vektörünün θ₁…θ_{d/2} frekanslı çiftler hâlinde pozisyona göre döndürülmesi.](../../../LLM/fig/paper_su2021_fig1.png)

> Figür: Su et al. (2021), *RoFormer: Enhanced Transformer with Rotary Position Embedding*, Figure 1 — [arXiv:2104.09864](https://arxiv.org/abs/2104.09864)


- RoPE embedding katmanında değil, **attention içinde**, Q ve K projeksiyonlarından hemen sonra uygulanır; **V döndürülmez**.
- Uzun bağlam: RoPE relative bir kodlama olduğu için bağlam uzatma yöntemlerine (Position Interpolation, NTK-aware scaling, **YaRN**) uygun bir zemin sağlar. Ancak RoPE **tek başına** eğitimde görülmeyen uzunluklara iyi extrapolate etmez; bu yöntemlerle frekanslar ölçeklenip kısa bir ek eğitim yapılır (Chen et al., 2023; Peng et al., 2023).

Llama referans kodu RoPE'yi karmaşık sayılarla uygular (her boyut çifti bir karmaşık sayı, rotasyon = $e^{i m\theta}$ ile çarpım):

```python
def precompute_freqs_cis(dim: int, end: int, theta: float = 10000.0):
    freqs = 1.0 / (theta ** (torch.arange(0, dim, 2)[: (dim // 2)].float() / dim))
    t = torch.arange(end, device=freqs.device)  # type: ignore
    freqs = torch.outer(t, freqs).float()  # type: ignore
    freqs_cis = torch.polar(torch.ones_like(freqs), freqs)  # complex64
    return freqs_cis


def apply_rotary_emb(
    xq: torch.Tensor,
    xk: torch.Tensor,
    freqs_cis: torch.Tensor,
) -> Tuple[torch.Tensor, torch.Tensor]:
    xq_ = torch.view_as_complex(xq.float().reshape(*xq.shape[:-1], -1, 2))
    xk_ = torch.view_as_complex(xk.float().reshape(*xk.shape[:-1], -1, 2))
    freqs_cis = reshape_for_broadcast(freqs_cis, xq_)
    xq_out = torch.view_as_real(xq_ * freqs_cis).flatten(3)
    xk_out = torch.view_as_real(xk_ * freqs_cis).flatten(3)
    return xq_out.type_as(xq), xk_out.type_as(xk)
```

> Kaynak: [meta-llama/llama — llama/model.py](https://github.com/meta-llama/llama/blob/689c7f261b9c5514636ecc3c5fefefcbb3e6eed7/llama/model.py#L80-L161) — `precompute_freqs_cis` ve `apply_rotary_emb`, satır 80–161 (uyarlanmıştır: docstring'ler çıkarıldı)

Hugging Face'in Llama implementasyonu aynı işi gerçek sayılarla, `rotate_half` ile yapar (notlardaki `apply_rope` bunun karşılığı):

```python
def rotate_half(x):
    """Rotates half the hidden dims of the input."""
    x1 = x[..., : x.shape[-1] // 2]
    x2 = x[..., x.shape[-1] // 2 :]
    return torch.cat((-x2, x1), dim=-1)
```

> Kaynak: [huggingface/transformers — modeling_llama.py, `rotate_half`](https://github.com/huggingface/transformers/blob/1d95f4f02a6d2dbfbbe5373b8af2325449259d3a/src/transformers/models/llama/modeling_llama.py#L119-L123) — `src/transformers/models/llama/modeling_llama.py`, satır 119–123; aynı dosyada `apply_rotary_pos_emb` `q_embed = (q * cos) + (rotate_half(q) * sin)` ve `k_embed = (k * cos) + (rotate_half(k) * sin)` döndürür.

![Üstte: 2024-era Transformer bloğu (RMSNorm → grouped-query attention + rotary embeddings → residual → RMSNorm → feedforward → residual). Altta: Transformer LLM'de rotary embeddings her bloğun self-attention'ına ayrı ayrı uygulanır; embedding katmanında değil.](../../../LLM/fig/p087_0.png)

![Transformer LLM: Tokenizer → Embeddings → Transformer block yığını (her birinde self-attention + FFNN, rotary embeddings self-attention'a giriyor) → LM head](../../../LLM/fig/p087_1.png)

### 9.6 Tokenizer Fertility ve Türkçe

- Tokenization sadece teknik bir detay değildir; özellikle Türkçe gibi **eklemeli (agglutinative)** dillerde hayati önem taşır.
- **Fertility**, kelime başına düşen ortalama token sayısıdır:

$$
\text{fertility} = \frac{\#\,\text{token}}{\#\,\text{kelime}}
$$

- İngilizce odaklı tokenizer'lar Türkçe kelimeleri anlamsız parçalara böler; hem işlem gücünü hem de KV cache alanını (token sayısı arttıkça) israf eder, hem de efektif context window'u küçültür. Türkçe odaklı modeller (ör. **BERTurk**) çok daha verimlidir.

```python
from transformers import AutoTokenizer

text = "Çekoslovakyalılaştıramadıklarımızdanmışsınız ve evlerimizdekilerden haberimiz yok."
for name in ["gpt2", "dbmdz/bert-base-turkish-cased"]:
    tok = AutoTokenizer.from_pretrained(name)
    n_tokens = len(tok.tokenize(text))
    print(f"{name:35s} fertility = {n_tokens / len(text.split()):.2f}")
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (`dbmdz/bert-base-turkish-cased` = BERTurk).

### 9.7 Mixture of Experts (MoE)

- Felsefe: **"Parametre ekle ama FLOPs (işlem yükü) ekleme."** Her katmanda tek bir devasa FFN yerine $N$ tane küçük uzman (**expert**) FFN bulunur.
- Bir **router** (gating) ağı, her token için sadece en iyi $k$ uzmanı seçer ve çıktılarını ağırlıklı toplar:

$$
\mathbf{y} = \sum_{i \in \text{TopK}(\mathbf{g}(\mathbf{x}),\, k)} g_i(\mathbf{x})\, E_i(\mathbf{x}),
\qquad \mathbf{g}(\mathbf{x}) = \text{softmax}(W_r \mathbf{x})
$$

- $k$ modele göre değişir: Mixtral 8x7B 8 uzmandan **2**'sini seçer (Jiang et al., 2024); DeepSeek-V3 256 routed uzmandan **8**'ini + 1 shared uzmanı kullanır.
- Böylece model yüzlerce milyar parametreli olsa bile her adımda sadece küçük bir kısmı aktif olur: DeepSeek-V3'te toplam **671B**, token başına aktif **37B** (DeepSeek-AI, 2024).
- Dikkat: Hesap (FLOPs) azalır ama **tüm** uzmanların ağırlıkları yine bellekte tutulmalıdır; ayrıca router'ın bazı uzmanlara yığılmaması için **load balancing** gerekir.

MoE katmanının Transformer bloğunun neresine oturduğunu Switch Transformer paper'ı (Fedus et al., 2022) en sade hâliyle çizer: self-attention aynen kalır, yoğun FFN'in yerini "Switching FFN Layer" alır. Sağdaki ayrıntıda iki token ("More" ve "Parameters") ayrı ayrı router'dan geçer; router her biri için bir olasılık dağılımı üretir ve token sadece en yüksek olasılıklı uzmana (FFN 2, $p = 0.65$; FFN 1, $p = 0.8$) gider, uzmanın çıktısı bu olasılıkla çarpılır. Switch, yukarıdaki formülün $k = 1$ özel durumudur.

![Switch Transformer encoder bloğu: dense FFN yerine sparse Switch FFN katmanı; her token için router 4 uzmandan birini seçiyor ve çıktıyı gate değeriyle (p = 0.65, p = 0.8) ölçekliyor.](../../../LLM/fig/paper_fedus2022_fig2.png)

> Figür: Fedus, Zoph & Shazeer (2022), *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity*, Figure 2 — [arXiv:2101.03961](https://arxiv.org/abs/2101.03961)

### 9.8 DeepSeek-V4 ve ultra-uzun bağlam

- **1 milyon token** limitini pratik hâle getirmek için iki sıkıştırılmış attention türünü katmanlar arasında dönüşümlü kullanır (DeepSeek-AI, 2026):
  - **Compressed Sparse Attention (CSA):** KV girdilerini dizi boyunca (yaklaşık 4×) sıkıştırır, sonra her query için bir indexer ile en ilgili sıkıştırılmış blokları (top-k) seçer: detaylı bölüm özetleri üzerinde arama.
  - **Heavily Compressed Attention (HCA):** Çok daha agresif (yaklaşık 128×) sıkıştırır ve seçim yapmadan tüm sıkıştırılmış bloklara yoğun (dense) attend eder: uzak geçmişe hızlı küresel erişim.

### 9.9 Transformers'ın ötesi: Mamba ve SSM

- Attention'ın dizi uzunluğuna göre **karesel** ($O(N^2)$) karmaşıklığına alternatif olarak geliştirilen **State-Space Models (SSM)** (ör. **Mamba**, Gu & Dao, 2023), **doğrusal** ($O(N)$) işlem yükü ve üretim sırasında **sabit bellek** (sabit boyutlu state, büyüyen KV cache yok) sunar.
- Ancak saf SSM'ler bütün geçmişi sabit boyutlu bir state'e sıkıştırdığı için **hassas veri geri çağırma (exact retrieval / copying)** görevlerinde zayıf kalır. Bu yüzden günümüzde **hybrid** (SSM + birkaç attention katmanı bir arada) yapılar tercih ediliyor (ör. Jamba).

Mamba paper'ının genel bakış figürü "sabit boyutlu state" fikrini somutlaştırır: her adımda önceki state $h_{t-1}$, $A$ matrisiyle güncellenip yeni girdi $x_t$ ile ($B_t$ üzerinden) birleşerek $h_t$ olur, çıktı $y_t$ ise $C_t$ ile okunur. Mamba'nın yeniliği mavi oklardaki **selection mechanism**: $B_t$, $C_t$ ve adım büyüklüğü $\Delta_t$ sabit değil, girdinin kendisinden projection ile üretilir, yani model neyi state'te tutup neyi unutacağına girdiye göre karar verir. Sağ alttaki piramit, genişletilmiş state'in sadece hızlı GPU SRAM'inde tutulduğunu (HBM'e yazılmadığını) gösterir; FlashAttention'daki I/O-aware fikrin SSM karşılığı (Ünite 10.6).

![Selective State Space Model: h_{t−1} → h_t güncellemesi A, B_t, C_t ile; B_t, C_t ve Δ_t girdiden projection ile seçiliyor (selection mechanism); state GPU SRAM'inde genişletiliyor.](../../../LLM/fig/paper_gu2023_fig1.png)

> Figür: Gu & Dao (2023), *Mamba: Linear-Time Sequence Modeling with Selective State Spaces*, Figure 1 — [arXiv:2312.00752](https://arxiv.org/abs/2312.00752)


### 9.10 Reasoning modelleri (o1, R1)

- Yeni bir mimari değildir; genellikle Llama benzeri Transformer yapılarıdır. Farkları **eğitim yöntemindedir**: RL ile kendi hatalarını düzelten uzun **thinking traces** üretmeyi öğrenirler (Ünite 6.4).
- Mimari açıdan en büyük etkisi: binlerce token'lık "içsel monologlar" ürettikleri için KV cache'i büyütürler ve **KV cache sıkıştırma** tekniklerini (MLA gibi) daha da zorunlu kılarlar.

**Sokratik düşünme egzersizi:** Modern mimarilerin neden LayerNorm yerine RMSNorm'u veya ReLU yerine SwiGLU'yu tercih ettiğini gördük. Peki bir model tasarlarken sadece MQA kullanarak bellekten maksimum tasarruf etmek yerine neden hâlâ GQA'yı "standart" kabul ediyoruz? Kafaların K/V kapasitesinin azalması modelin hangi dilbilimsel yeteneklerini kısıtlar? (Kaynak: ders materyali *Modern LLM Architectures*, Section 3.4 & 3.5.)

- Kısa cevap: Farklı query head'leri farklı ilişki türlerine (sözdizimi, coreference, uzak bağımlılık, pozisyonel kalıplar) bakar; MQA'da hepsi **aynı** K/V temsilini paylaştığı için bu çeşitlilik daralır ve özellikle uzun bağlamda ince ayrımlar (kim kimi kastediyor, hangi bilgi nereden alınmalı) zayıflar. GQA birkaç farklı K/V "bakış açısı"nı korur; bellek kazancının çoğunu alırken bu kaybı büyük ölçüde önler. Ayrıca MQA eğitimi daha az stabildir.

### 9.11 Modern LLM mimarilerini koda dökmek (kompakt notlar)

**1. KV Cache.** Autoregressive üretimde geçmişi tekrar hesaplamamak için `past_key_values` kullanılır; adım başına **yeni hesaplama** $O(n)$'den $O(1)$'e iner (attention okuması yine $O(n)$, bkz. 9.3).

```python
# use_cache=True (varsayılan): sadece yeni token'ın K/V vektörleri hesaplanır.
out_fast = model.generate(**inputs, max_new_tokens=30, use_cache=True)
# use_cache=False: her adımda tüm dizi tekrar hesaplanır.
out_slow = model.generate(**inputs, max_new_tokens=30, use_cache=False)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (`use_cache` Hugging Face `GenerationConfig` parametresidir).

- *Analiz:* Çok uzun bağlamlarda `use_cache=False` sadece hızı mı etkiler, VRAM'i de mi? Kısa cevap: İkisini de. Cache kapalıyken kalıcı bir KV cache tutulmaz (o bellek kazanılır), ama her adımda tüm dizi yeniden işlendiği için hesap ve geçici aktivasyon belleği dizi uzunluğuyla büyür; uzun bağlamda bu çok yavaştır. Cache açıkken hız yüksektir ama KV cache bağlamla doğrusal büyüyen kalıcı bir VRAM tüketicisidir (yukarıdaki formül).

**2. SwiGLU FFN katmanı (Llama tarzı).** Girdiyi seçici olarak bastıran veya yükselten bir **gate** mekanizması içeren 3 matrisli yapı:

```python
import torch.nn as nn
import torch.nn.functional as F

class SwiGLU_FFN(nn.Module):
    def __init__(self, d_model, hidden_dim):
        super().__init__()
        self.w1 = nn.Linear(d_model, hidden_dim, bias=False)  # Gate yolu
        self.w2 = nn.Linear(hidden_dim, d_model, bias=False)  # Down-projection
        self.w3 = nn.Linear(d_model, hidden_dim, bias=False)  # Up-projection

    def forward(self, x):
        # Swish(W1 x) * W3 x -> kapı mekanizması (element-wise çarpım)
        return self.w2(F.silu(self.w1(x)) * self.w3(x))
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (Llama `FeedForward.forward` ile aynı formül; Llama'da bias yoktur).

- *Analiz:* Üçüncü matrisin varlığı hangi özellikleri "geçireceğine" karar verme esnekliğini nasıl etkiler? Kısa cevap: $W_3\mathbf{x}$ içerik (ne taşınacak), $\text{SiLU}(W_1\mathbf{x})$ ise kapı (ne kadar taşınacak) olur. Kapı girdiye bağlı ve her boyut için ayrı olduğu için model, aynı feature'ı bir bağlamda tamamen kapatıp başka bir bağlamda yükseltebilir; tek aktivasyonlu FFN'de bu "çarpımsal etkileşim" yoktur.

**3. RMSNorm.** LayerNorm'un aksine ortalama çıkarma (re-centering) yapmaz; daha verimlidir ve derin ağlarda eğitimi stabilize eder.

```python
import torch

def rms_norm(x, weight, eps=1e-6):
    # mean(x^2) üzerinden karekök; x - mean(x) işlemi yoktur.
    norm = x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps)
    return norm * weight
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (yukarıdaki Llama `RMSNorm._norm` ile aynı işlem).

- *Analiz:* Neden `eps` ekliyoruz? Kısa cevap: Vektörün tüm elemanları sıfıra çok yakınsa $\text{mean}(x^2) \approx 0$ olur ve `rsqrt` sonsuza gider (**sıfıra bölünme** / sayısal patlama). `eps` paydayı alttan sınırlar.

**4. RoPE.** Mutlak embedding katmanında değil, attention içinde Q ve K projeksiyonlarından hemen sonra uygulanır; V döndürülmez.

```python
def apply_rope(q, k, cos, sin):
    # Q ve K vektörleri pozisyona göre rotasyona uğratılır.
    q_embed = (q * cos) + (rotate_half(q) * sin)
    k_embed = (k * cos) + (rotate_half(k) * sin)
    return q_embed, k_embed  # V vektörü bu işleme girmez
```

> Not: bu örnek, Hugging Face `apply_rotary_pos_emb` fonksiyonunun sadeleştirilmiş hâlidir (bkz. yukarıdaki `rotate_half` kaynağı).

- *Analiz:* Neden V'yi döndürmüyoruz? Kısa cevap: Pozisyon bilgisinin amacı **kime ne kadar bakılacağını** (Q·K skorlarını) etkilemektir; bu yüzden sadece Q ve K döndürülür. V ise taşınan **içeriktir**; V'yi pozisyona göre döndürseydik, aynı kelimenin içeriği farklı pozisyonlarda farklı yönlere bakan vektörler olarak toplanırdı ve weighted sum'da anlamlar birbirini bozar, relative-position özelliği de (skorlarda) bir fayda sağlamadan içerik kirlenirdi.

**5. Hugging Face Auto sınıfları.** `AutoModel` ham hidden state döndürürken `AutoModelForCausalLM` kelime olasılıklarını (logits) döndüren bir üretim kafası (LM head) içerir.

```python
from transformers import AutoModel, AutoModelForCausalLM

# Sadece embedding veya özellik çıkarımı (head'siz model):
base_model = AutoModel.from_pretrained("google-bert/bert-base-uncased")
# Metin üretimi için (decoder-only):
gen_model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.1-8B")
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

- *Analiz:* Bir kodda `outputs.pooler_output` görüyorsan bu ne söyler? Kısa cevap: Model BERT tarzı bir **encoder**'dır ve pre-training'de `[CLS]` üzerinden **NSP** görevi vardı (pooler = Linear + Tanh, Ünite 4.5). Decoder-only LLM'lerde pooler yoktur.

### Sık yapılan hatalar / sınav tuzakları

- RoPE'yi V'ye uygulamak (Pratik 8-C) veya embedding katmanına eklemek: sadece Q ve K, attention içinde.
- GQA'da `n_heads % n_kv_heads != 0` seçmek: gruplar eşit bölünmeli (32 / 8 = 4 query head per KV head).
- KV cache'in "her şeyi $O(1)$ yaptığını" sanmak: yeni hesap sabit, attention okuması bağlamla doğrusal.
- MoE'de "aktif parametre az, o hâlde bellek de az" sanmak: tüm uzmanlar bellekte durur.
- RMSNorm'un ortalamayı çıkardığını sanmak: çıkarmaz; bias'ı da yoktur.
- Pre-norm ile post-norm'u karıştırmak: modern LLM'ler pre-norm, BERT ve orijinal Transformer post-norm.
- SwiGLU'da hidden boyutu $4d$ almak: parametre eşitliği için $\approx \frac{8}{3}d$.

### Endüstride

- Hugging Face'te modern mimariler `config.json`'dan okunur: `num_key_value_heads` (GQA), `rope_theta` / `rope_scaling` (RoPE, YaRN), `hidden_act: "silu"` (SwiGLU), `rms_norm_eps`.
- Serving motorları (vLLM, TensorRT-LLM, SGLang, llama.cpp) GQA/MLA ve KV cache yönetimini (PagedAttention) yerleşik olarak optimize eder (Ünite 10).
- MoE modelleri (Mixtral, DeepSeek-V3, Qwen-MoE) çok GPU'lu expert parallelism ile sunulur.
- Türkçe uygulamalarda tokenizer fertility ölçmek, model seçiminde maliyet ve context hesabının parçasıdır.

### Pratik

#### Araya Pratik 8: Modern LLM Mimarileri

**08-A — Kısa Hatırlatma**

- RoPE Q ve K üzerinde pozisyon bilgisini döndürür; V döndürülmez.
- GQA/MQA KV paylaşımıyla memory bandwidth baskısını azaltır.
- SwiGLU modern FFN/MLP tarafında gated aktivasyon sağlar.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | Embedding alınır | [U08-P1: ______] |
| 2 | RMSNorm uygulanır | [U08-P2: ______] |
| 3 | Q/K üzerine RoPE | [U08-P3: ______] |
| 4 | GQA ile KV paylaşımı | [U08-P4: ______] |
| 5 | SwiGLU MLP ve residual | [U08-P5: ______] |

Cevap Anahtarı: P1=embedding; P2=RMSNorm; P3=RoPE; P4=GQA; P5=SwiGLU

**08-B — Kritik Kodlar (Boşluklu)**

```python
def llama_block(x, positions):
    x_norm = [U08-01: ______](x)
    q = x_norm @ W_q
    k = x_norm @ W_k
    v = x_norm @ W_v
    q = apply_rope([U08-02: ______], positions)
    k = apply_rope([U08-03: ______], positions)
    attn = grouped_query_attention(q, k, [U08-04: ______])
    x = x + attn @ W_o
    y = [U08-05: ______](x)
    gate = silu(y @ W_gate)
    up = y @ W_up
    return x + (gate * [U08-06: ______]) @ W_down
```

Cevap Anahtarı: U08-01=RMSNorm; U08-02=q; U08-03=k; U08-04=v; U08-05=RMSNorm; U08-06=up

**08-C — Output / Davranış Tahmini**

```python
q_heads = 32
kv_heads = 8
print(q_heads // kv_heads)
print('GQA' if kv_heads < q_heads else 'MHA')
```

Cevap Anahtarı: `4`; `GQA`

**Kod Hatası ve Nedeni**

```python
v = apply_rope(v, positions)
```

Cevap Anahtarı: RoPE V'ye uygulanmaz; value vektörü taşınan semantik içeriği temsil eder.

**08-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | Modern LLM Mimarileri konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | RoPE Q ve K üzerinde pozisyon bilgisini döndürür; V döndürülmez. | | |
| 3 | Modern LLM Mimarileri için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | Modern LLM Mimarileri sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. Modern LLM Mimarileri ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**08-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | RoPE Q ve K üzerinde pozisyon bilgisini döndürür; V döndürülmez ________. |
| 2 | GQA/MQA KV paylaşımıyla memory bandwidth baskısını azaltır ________. |
| 3 | SwiGLU modern FFN/MLP tarafında gated aktivasyon sağlar ________. |
| 4 | Modern LLM Mimarileri pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) kritik ifade; 2) kritik ifade; 3) kritik ifade; 4) RoPE

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Vaswani, A., et al. (2017). *Attention Is All You Need.* [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- Touvron, H., et al. (2023). *LLaMA: Open and Efficient Foundation Language Models.* [arXiv:2302.13971](https://arxiv.org/abs/2302.13971)
- Grattafiori, A., et al. (2024). *The Llama 3 Herd of Models.* [arXiv:2407.21783](https://arxiv.org/abs/2407.21783)
- Shazeer, N. (2019). *Fast Transformer Decoding: One Write-Head is All You Need* (MQA). [arXiv:1911.02150](https://arxiv.org/abs/1911.02150)
- Ainslie, J., et al. (2023). *GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints.* EMNLP. [arXiv:2305.13245](https://arxiv.org/abs/2305.13245)
- DeepSeek-AI (2024). *DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model* (MLA). [arXiv:2405.04434](https://arxiv.org/abs/2405.04434)
- DeepSeek-AI (2024). *DeepSeek-V3 Technical Report.* [arXiv:2412.19437](https://arxiv.org/abs/2412.19437)
- DeepSeek-AI (2026). *DeepSeek-V4: Towards Highly Efficient Million-Token Context Intelligence.* [arXiv:2606.19348](https://arxiv.org/abs/2606.19348); özet: [Hugging Face blog](https://huggingface.co/blog/deepseekv4)
- Zhang, B., & Sennrich, R. (2019). *Root Mean Square Layer Normalization.* NeurIPS. [arXiv:1910.07467](https://arxiv.org/abs/1910.07467)
- Shazeer, N. (2020). *GLU Variants Improve Transformer.* [arXiv:2002.05202](https://arxiv.org/abs/2002.05202)
- Xiong, R., et al. (2020). *On Layer Normalization in the Transformer Architecture* (pre-norm). ICML. [arXiv:2002.04745](https://arxiv.org/abs/2002.04745)
- Su, J., et al. (2021). *RoFormer: Enhanced Transformer with Rotary Position Embedding.* [arXiv:2104.09864](https://arxiv.org/abs/2104.09864)
- Chen, S., et al. (2023). *Extending Context Window of Large Language Models via Positional Interpolation.* [arXiv:2306.15595](https://arxiv.org/abs/2306.15595)
- Peng, B., et al. (2023). *YaRN: Efficient Context Window Extension of Large Language Models.* [arXiv:2309.00071](https://arxiv.org/abs/2309.00071)
- Shazeer, N., et al. (2017). *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer.* [arXiv:1701.06538](https://arxiv.org/abs/1701.06538)
- Fedus, W., Zoph, B., & Shazeer, N. (2022). *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity.* JMLR 23. [arXiv:2101.03961](https://arxiv.org/abs/2101.03961)
- Jiang, A. Q., et al. (2024). *Mixtral of Experts.* [arXiv:2401.04088](https://arxiv.org/abs/2401.04088)
- Gu, A., & Dao, T. (2023). *Mamba: Linear-Time Sequence Modeling with Selective State Spaces.* [arXiv:2312.00752](https://arxiv.org/abs/2312.00752)
- Lieber, O., et al. (2024). *Jamba: A Hybrid Transformer-Mamba Language Model.* [arXiv:2403.19887](https://arxiv.org/abs/2403.19887)
- Geva, M., et al. (2021). *Transformer Feed-Forward Layers Are Key-Value Memories.* [arXiv:2012.14913](https://arxiv.org/abs/2012.14913)
- Schweter, S. (2020). *BERTurk — BERT models for Turkish.* [Zenodo / Hugging Face: dbmdz/bert-base-turkish-cased](https://huggingface.co/dbmdz/bert-base-turkish-cased)
- Kod: [meta-llama/llama — model.py](https://github.com/meta-llama/llama/blob/689c7f261b9c5514636ecc3c5fefefcbb3e6eed7/llama/model.py), [transformers — modeling_llama.py](https://github.com/huggingface/transformers/blob/1d95f4f02a6d2dbfbbe5373b8af2325449259d3a/src/transformers/models/llama/modeling_llama.py)
