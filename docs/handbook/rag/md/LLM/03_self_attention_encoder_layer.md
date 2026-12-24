---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 3 — Self-Attention, Multi-Head Attention ve Encoder Layer"
language: tr
source: LLM/03_self_attention_encoder_layer.md
covers:
  - "Self-Attention: Query / Key / Value sezgisi ve 4 adımlı hesap (sayısal örnekle)"
  - "Scaled Dot-Product Attention formülü, $\\sqrt{d_k}$ neden var"
  - "Multi-Head Attention: Split → Attend → Concatenate → Project; $W^O$ neden gerekli"
  - "Residual Connections, Layer Normalization"
  - "Feed-Forward Network (FFN): communication vs computation, boya analojisi, key-value memory"
  - "Encoder layer'ın kesin sırası ve BERT pre-training görevleri (MLM, NSP)"
  - "Araya Pratik 3 (cevap anahtarlı)"
sections:
  - {line: 41, title: "3.1 Self-Attention nedir?"}
  - {line: 56, title: "3.2 Self-Attention süreci: adım adım"}
  - {line: 201, title: "3.3 Multi-Head Attention"}
  - {line: 275, title: "3.4 Residual Connections & Layer Normalization"}
  - {line: 305, title: "3.5 The Feed-Forward Network (FFN)"}
  - {line: 346, title: "3.6 Encoder layer'ın kesin sırası (exact sequence)"}
  - {line: 376, title: "3.7 BERT'in pre-training görevleri"}
  - {line: 445, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 456, title: "Endüstride"}
  - {line: 462, title: "Pratik"}
  - {line: 561, title: "Kaynaklar"}
---

## Ünite 3 — Self-Attention, Multi-Head Attention ve Encoder Layer

**Bu bölümde:**

- Self-Attention: Query / Key / Value sezgisi ve 4 adımlı hesap (sayısal örnekle)
- Scaled Dot-Product Attention formülü, $\sqrt{d_k}$ neden var
- Multi-Head Attention: Split → Attend → Concatenate → Project; $W^O$ neden gerekli
- Residual Connections, Layer Normalization
- Feed-Forward Network (FFN): communication vs computation, boya analojisi, key-value memory
- Encoder layer'ın kesin sırası ve BERT pre-training görevleri (MLM, NSP)
- Araya Pratik 3 (cevap anahtarlı)

### 3.1 Self-Attention nedir?

- **Self-Attention**, her bir token'ın dizi içindeki diğer tüm token'lara bakarak hangisine ne kadar ağırlık (**attention**) vermesi gerektiğine karar verdiği temel mekanizmadır.
- Bu mekanizma, BERT'in kelimeleri sadece sözlük anlamıyla değil, içinde bulundukları bağlama göre temsil etmesini sağlayan **context-aware representations** mantığının temelidir.
- Mekanizmanın sezgisel anlaşılması için Query, Key ve Value kavramlarını bir **arama motoru** benzetmesiyle düşünebiliriz:
  - **Query**: o anki token'ın "ne aradığı" (search criteria).
  - **Key**: her bir token'ın "ne içerdiği" (label).
  - **Value**: eşleşme sağlandığında sunulan "asıl bilgi" (actual information).

Bağlama göre temsilin gerçek bir örneği: Transformer paper'ının ekindeki görselleştirmede encoder'ın 5. katmanında "making" kelimesi uzaktaki "more difficult" kelimelerine güçlü attend ediyor ve "making ... more difficult" ifadesini tamamlıyor. Her renk farklı bir attention head'dir; aynı ilişkiyi birden çok head yakalıyor.

![Encoder self-attention (6 katmanın 5.'si): "making" token'ı uzun mesafedeki "more difficult" token'larına attend ediyor; renkler farklı head'leri gösteriyor.](../../../LLM/fig/paper_vaswani2017_fig3.png)

> Figür: Vaswani et al. (2017), *Attention Is All You Need*, Figure 3 — [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)

### 3.2 Self-Attention süreci: adım adım

#### Adım 1 — Girdiden Q, K, V vektörlerinin üretilmesi (Linear Projection)

- Giriş matrisi $X$, öğrenilmiş ağırlık matrisleri olan $W^Q$, $W^K$ ve $W^V$ ile çarpılarak her kelime için özelleşmiş $Q$, $K$, $V$ vektörleri oluşturulur (project into Q, K, V):

$$
Q = X W^Q \qquad K = X W^K \qquad V = X W^V
$$

![Sol: her kelimenin x vektöründen q, k, v vektörleri çıkar. Sağ: matris hâli, X çarpı W eşittir Q / K / V](../../../LLM/fig/p018_1.png)

**Adım 1.0 — W matrisleri nereden geliyor? Nasıl bulunuyor?**

- Görseldeki $W^Q$ (mor), $W^K$ (turuncu) ve $W^V$ (mavi) matrisleri o anki kelimeden bağımsızdır. Bunlar modelin içindeki "kalıcı ağırlıklardır" (weights).
- Nasıl bulunurlar? Tıpkı pozisyon embedding'lerinde olduğu gibi, eğitime başlarken içleri tamamen rastgele sayılarla doludur. Model milyonlarca metin okuyup hata (**loss**) yapa yapa, geriye yayılım (**backpropagation**) algoritması ile bu matrislerin içindeki sayıları günceller.
- Amaçları: doğru q, k, v vektörlerini üretebilmek için en iyi çarpan sayılarını bulmaktır. Öğrenme bitince bu matrisler sabitlenir.

**Adım 1.1 — Eldeki girdiler (X) ve öğrenilmiş W matrisleri**

Elimizde iki kelimenin, kendi anlamını ve konumunu içeren girdi vektörü ($X$) var (1×4 boyutlu):

- $x_1$ ("Thinking") $= [\,1.0,\ 0.2,\ -0.1,\ 0.5\,]$
- $x_2$ ("Machines") $= [\,-0.5,\ 1.1,\ 0.3,\ -0.2\,]$

Modelin hafızasından "öğrenilmiş" $W^Q$ matrisini çağırıyoruz (4×3 boyut):

$$
W^Q = \begin{bmatrix} 0.1 & 0.5 & -0.2 \\ -0.3 & 0.1 & 0.4 \\ 0.8 & -0.1 & 0.0 \\ 0.2 & 0.3 & 0.5 \end{bmatrix}
$$

**Adım 1.2 — q, k, v vektörleri nasıl bulunur? (Hesaplama adımı)**

Bu vektörler, o anki kelimenin $x$ vektörü ile ilgili $W$ matrisinin matris çarpımı (her sütunla dot product) yapılmasıyla **anlık** olarak bulunur.

Kelime 1, "Thinking" ($x_1$):

$$
\begin{aligned}
q_1 = x_1 W^Q = [\; & 1.0(0.1) + 0.2(-0.3) + (-0.1)(0.8) + 0.5(0.2), \\
 & 1.0(0.5) + 0.2(0.1) + (-0.1)(-0.1) + 0.5(0.3), \\
 & 1.0(-0.2) + 0.2(0.4) + (-0.1)(0.0) + 0.5(0.5) \;] = [\,0.06,\ 0.68,\ 0.13\,]
\end{aligned}
$$

- $k_1 = x_1 W^K \rightarrow [\,-0.15,\ 0.22,\ 0.40\,]$ ($W^K$ nottaki örnekte verilmemiş; sonuç temsilîdir)
- $v_1 = x_1 W^V \rightarrow [\,0.80,\ -0.10,\ 0.15\,]$ (temsilî)

Kelime 2, "Machines" ($x_2$):

- $q_2 = x_2 W^Q = [\,-0.18,\ -0.23,\ 0.44\,]$
- $k_2 = x_2 W^K \rightarrow [\,0.55,\ -0.12,\ -0.05\,]$ (temsilî)
- $v_2 = x_2 W^V \rightarrow [\,-0.30,\ 0.45,\ 0.60\,]$ (temsilî)

Sonuçlar 1×3 boyutludur: örnekte $d_{\text{model}} = 4$, $d_k = 3$.

**Özet:**

- $W$ matrisleri **eğitim** (training) sırasında milyonlarca kez güncellenerek "öğrenilir".
- q, k, v vektörleri ise **çıkarım** (inference / forward pass) sırasında $X$'in $W$ ile çarpılmasıyla "hesaplanır".

#### Adım 2 — Score: Query ile Key'lerin dot product'ı

- Her bir Query ile tüm Key'lerin **dot product**'ı alınarak **attention scores** hesaplanır; bu işlem aslında her bir kelime çiftinin birbirleriyle ne kadar alakalı (similar) olduğunu ölçer.
- $Q K^{\top}$ işlemindeki $\top$ harfi, matrisin **transpozunu** (transpose) temsil eder; bu sayede her bir Query vektörünü tüm Key vektörleriyle aynı anda karşılaştırabiliriz. Sonuç $n \times n$ boyutlu bir skor matrisidir ($n$ = token sayısı).

#### Adım 3 — Scale ve Softmax

- Elde edilen skorlar $\sqrt{d_k}$ değerine bölünerek **scale** edilir. Bu işlemin felsefesi, çok büyük değerlerin softmax fonksiyonunu doyurarak **near-zero gradients** (sıfıra yakın gradyanlar) oluşturmasını ve dolayısıyla eğitimin durmasını engellemektir. ($d_k$ büyüdükçe dot product'ın varyansı $d_k$ ile orantılı büyür; $\sqrt{d_k}$'ya bölmek varyansı 1 civarında tutar.)
- Ardından **softmax** uygulanarak toplamları 1 olan **attention weights** (olasılıklar) elde edilir; bu ağırlıklar modelin hangi kelimeye ne kadar odaklanacağını belirleyen kesin talimatlardır.

![Score: q1·k1 = 112, q1·k2 = 96. sqrt(d_k) = 8'e bölünce 14 ve 12. Softmax sonrası 0.88 ve 0.12](../../../LLM/fig/p025_1.png)

Şekildeki sayılarla: $d_k = 64 \Rightarrow \sqrt{d_k} = 8$; $112/8 = 14$, $96/8 = 12$; $\text{softmax}([14, 12]) = [0.88, 0.12]$.

#### Adım 4 — Weighted sum

- Her bir Value vektörü kendi attention weight değeriyle çarpılır ve hepsi toplanır (**weighted sum**). Sonuçta her bir kelime için, komşularından topladığı bilgilerle harmanlanmış **context-enriched representation** ($z$) oluşur.

![Softmax ağırlıkları value vektörleriyle çarpılır ve toplanır: z1, z2](../../../LLM/fig/p026_0.png)

#### Tek formül: Scaled Dot-Product Attention

$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^{\top}}{\sqrt{d_k}}\right) V
$$

- $Q, K \in \mathbb{R}^{n \times d_k}$, $V \in \mathbb{R}^{n \times d_v}$; $d_k$: key/query boyutu; softmax her satır (her query) için key'ler üzerinde, yani **son boyutta** uygulanır.

![Matris hâli: softmax(Q çarpı K transpoz bölü kök d_k) çarpı V eşittir Z](../../../LLM/fig/p026_1.png)

PyTorch'un resmî referans implementasyonu (formülün birebir karşılığı; `is_causal` kısmı Ünite 5'te lazım olacak):

```python
# Efficient implementation equivalent to the following:
def scaled_dot_product_attention(query, key, value, attn_mask=None, dropout_p=0.0,
        is_causal=False, scale=None, enable_gqa=False) -> torch.Tensor:
    L, S = query.size(-2), key.size(-2)
    scale_factor = 1 / math.sqrt(query.size(-1)) if scale is None else scale
    attn_bias = torch.zeros(L, S, dtype=query.dtype, device=query.device)
    if is_causal:
        assert attn_mask is None
        temp_mask = torch.ones(L, S, dtype=torch.bool).tril(diagonal=0)
        attn_bias.masked_fill_(temp_mask.logical_not(), float("-inf"))

    if attn_mask is not None:
        if attn_mask.dtype == torch.bool:
            attn_bias.masked_fill_(attn_mask.logical_not(), float("-inf"))
        else:
            attn_bias = attn_mask + attn_bias

    if enable_gqa:
        key = key.repeat_interleave(query.size(-3)//key.size(-3), -3)
        value = value.repeat_interleave(query.size(-3)//value.size(-3), -3)

    attn_weight = query @ key.transpose(-2, -1) * scale_factor
    attn_weight += attn_bias
    attn_weight = torch.softmax(attn_weight, dim=-1)
    attn_weight = torch.dropout(attn_weight, dropout_p, train=True)
    return attn_weight @ value
```

> Kaynak: [torch.nn.functional.scaled_dot_product_attention](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html) — PyTorch v2.9.0, [`torch/nn/functional.py#L5816-L5841`](https://github.com/pytorch/pytorch/blob/v2.9.0/torch/nn/functional.py#L5816-L5841)

Yukarıdaki sayısal örneği doğrulamak için:

```python
import torch

X = torch.tensor([[1.0, 0.2, -0.1, 0.5],      # Thinking
                  [-0.5, 1.1, 0.3, -0.2]])    # Machines
W_Q = torch.tensor([[0.1, 0.5, -0.2],
                    [-0.3, 0.1, 0.4],
                    [0.8, -0.1, 0.0],
                    [0.2, 0.3, 0.5]])
print(X @ W_Q)
# tensor([[ 0.0600,  0.6800,  0.1300],
#         [-0.1800, -0.2300,  0.4400]])

scores = torch.tensor([112.0, 96.0]) / 8     # sqrt(d_k) = 8
print(torch.softmax(scores, dim=-1))         # tensor([0.8808, 0.1192])
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 3.3 Multi-Head Attention

- **Multi-Head Attention** yapısında, model tek bir attention fonksiyonu yerine bu süreci paralel olarak çalışan birden fazla **attention head** (kafa) grubuna böler.
- Her kafa kendi $W^Q$, $W^K$ ve $W^V$ matrislerine sahiptir; bu da modelin aynı anda farklı dilbilimsel ilişkileri (örneğin bir kafanın özne-yüklem uyumuna bakarken diğerinin semantik benzerliğe odaklanması gibi) yakalamasını sağlar.
- Kafalardan gelen tüm çıktılar uç uca eklenip (**concatenate**) bir **output projection** matrisi ($W^O$) ile çarpılır; bu son adım farklı kafaların topladığı bilgilerin birbiriyle etkileşime girmesini sağlayarak süreci tamamlar.

$$
\text{MultiHead}(Q, K, V) = \text{Concat}(\text{head}_1, \ldots, \text{head}_h)\, W^O \qquad \text{head}_i = \text{Attention}(Q W_i^Q,\; K W_i^K,\; V W_i^V)
$$

| | BERT-Base | BERT-Large |
|---|---|---|
| Number of heads | 12 | 16 |
| Dimension per head | 64 (768 / 12) | 64 (1024 / 16) |
| Total hidden size | 768 | 1024 |

![Sol: Scaled Dot-Product Attention (MatMul, Scale, Mask (opt.), SoftMax, MatMul). Sağ: Multi-Head Attention (Linear, h adet attention, Concat, Linear)](../../../LLM/fig/p027_0.png)

#### Nasıl çalışır?

1. **Böl (Split):** Input, 12 ayrı Q, K, V setine bölünür; bunların her biri 64 boyutlu bir **subspace** içerisinde bağımsız olarak operate eder.
   - Bu "parçala ve yönet" stratejisi, toplam 768 boyutluk veriyi 12 farklı kafaya dağıtarak, her bir kafanın verinin farklı bir kesitine ve nüansına odaklanmasını sağlar; böylece model aynı anda metindeki farklı desenleri tarayabilir.
2. **Attend:** Her kafa (head) kendi içinde bağımsız olarak **Scaled Dot-Product Attention** hesaplar.
3. **Concatenate:** 12 kafadan gelen çıktılar yan yana dizilir; böylece tekrar $12 \times 64 = 768$ boyutlu bir yapı elde edilir.
4. **Project:** Elde edilen bu birleşik vektör, output projection matrix ($W^O$, $768 \times 768$) ile çarpılır; bu adım, kafalar arası bilgilerin karışmasını (mix) sağlar.

#### Görsel üzerinden (8 kafalı "Thinking Machines" örneği)

![Multi-head attention'ın 5 adımı: cümle, embedding, 8 kafaya bölme, her kafada attention (Z0..Z7), concat + W^O ile nihai Z](../../../LLM/fig/p028_0.png)

- **Adım 1 ve 2 — Girdi cümlesi ve embedding:** "Thinking Machines" cümlesi modele girer ve önceki aşamalardan (embedding veya alt katmandan) gelen girdi matrisi $X$ (veya $R$) elde edilir. Görseldeki 2 satırlı (kelime), 4 sütunlu (boyut) yeşil matris budur. (İlk encoder dışındaki katmanlarda embedding yoktur; doğrudan alttaki encoder'ın çıktısı $R$ ile başlanır.)
- **Adım 3 — 8 kafaya bölme ve Q, K, V üretimi:** Model, cümlenin bağlamını (özne-yüklem ilişkisi, zaman vb.) tek bir açıdan değil, 8 farklı açıdan (head) incelemek ister. Girdi $X$ matrisi, her kafa için **bağımsız** olarak öğrenilen farklı $W^Q$, $W^K$, $W^V$ ağırlık matrisleriyle çarpılır.
  - Head 0: $X$, $W_0^Q, W_0^K, W_0^V$ ile çarpılır → $Q_0, K_0, V_0$.
  - Head 1: $X$, $W_1^Q, W_1^K, W_1^V$ ile çarpılır → $Q_1, K_1, V_1$.
  - Bu işlem paralel olarak 8 farklı head için de yapılır.
- **Adım 4 — Attention hesabı ile Z matrislerini bulma:** Her kafa, diğerlerinden bağımsız şekilde kendi Q, K, V'sini kullanarak standart self-attention formülünü uygular. Head 0 kendi matrisleriyle $Z_0$'ı, Head 7 kendi matrisleriyle $Z_7$'yi üretir. Artık elimizde cümleye farklı açılardan bakmış 8 farklı bağlamsal sonuç ($Z_0$–$Z_7$) vardır.
- **Adım 5 — Birleştirme ve $W^O$ ile çarpma:** Sistem bu 8 farklı tecrübeyi uç uca ekleyerek (concatenate) tek bir geniş matris oluşturur. Ardından bu matris, $W^O$ (output weight matrix) ile çarpılarak **nihai $Z$** matrisini oluşturur.

#### Neden $W^O$ (Output Projection) matrisine ihtiyacımız var?

1. **Boyut eşitleme:** Görseldeki gibi her kafanın çıktısı kendi başına geniş tutulursa, 8 matris uç uca eklendiğinde toplam boyut büyür; oysa bir sonraki Transformer katmanı orijinal boyutla (örnekte 2×4) çalışacak şekilde tasarlanmıştır. $W^O$ bu yapıyı tekrar $d_{\text{model}}$ boyutuna projekte eder. (BERT'te her kafa $768/12 = 64$ boyutlu olduğundan concat zaten 768 eder; $W^O$ yine de $768 \times 768$ olarak durur, çünkü asıl işi ikinci maddedir.)
2. **Bilgileri sentezleme:** Uç uca ekleme işlemi verileri sadece yan yana koyar, onları birbiriyle konuşturmaz. $W^O$ yine eğitimle öğrenilen bir filtredir. 8 farklı "kafanın" çıkardığı 8 farklı dersi alır, bunları birbiriyle harmanlar, önemsiz kısımları bastırır ve cümlenin nihai bağlamını içeren tek bir $Z$ temsili (sentez) yaratır.

- Concatenation işleminden sonra bilgiler sadece yan yana dizilmiştir; kafalar henüz birbirleriyle "konuşmamıştır".
- $W^O$ lineer bir katmandır ve kafaların hangi kombinasyonlarının en işe yarar olduğunu bulmak için eğitilir.
- Bu matris olmadan, **isolated** (izole) kalmış kanallar asla birbiriyle **interact** edemezdi; $W^O$ bir orkestra şefi gibi davranarak farklı kafalardan gelen sinyalleri uyumlu bir bütüne dönüştürür.

#### Neden Multiple Heads kullanılır?

- Farklı kafalar farklı **linguistic relationships** yakalayabilir; örneğin 1. kafa **syntactic dependency** (özne-yüklem uyumu) üzerine uzmanlaşırken, 2. kafa **co-reference** (zamir eşleşmesi), 3. kafa ise **semantic similarity** (anlamsal benzerlik) bilgisini takip edebilir.
  - Paper'daki kanıt: aynı katmanda (5/6) iki farklı head'in aynı cümle üzerindeki attention'ı tamamen farklı desenler çiziyor; yeşil head geniş kapsamlı, uzun mesafeli bağlar kurarken kırmızı head çoğunlukla komşu kelimeler arasında yerel, yapısal bağlar kuruyor. Head'ler farklı görevleri kendiliğinden öğreniyor.

![Encoder self-attention'da 5. katmandan iki farklı head (üstte yeşil, altta kırmızı), aynı cümle için belirgin biçimde farklı, cümle yapısıyla ilişkili desenler öğreniyor.](../../../LLM/fig/paper_vaswani2017_fig5.png)

> Figür: Vaswani et al. (2017), *Attention Is All You Need*, Figure 5 — [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)

- Unutma ki, Self-Attention tek başına sadece bir "iletişim" (communication) aracıdır ve value'ların sadece ağırlıklı ortalamasını alabilir; bu bağlamsal bilginin üzerine yeni özellikler inşa etmek için bir sonraki aşama olan doğrusal olmayan (nonlinear) **FFN** katmanına ihtiyaç duyarız.

PyTorch'ta hazır katman:

```python
import torch
import torch.nn as nn

mha = nn.MultiheadAttention(embed_dim=768, num_heads=12, batch_first=True)
x = torch.randn(2, 5, 768)                 # (batch, seq_len, hidden)
out, attn = mha(x, x, x)                   # self-attention: query = key = value = x
print(out.shape, attn.shape)               # torch.Size([2, 5, 768]) torch.Size([2, 5, 5])
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (`nn.MultiheadAttention` PyTorch API'sidir; dönen `attn` varsayılan olarak kafalar üzerinden ortalanmış ağırlıklardır).

Split → Attend → Concatenate → Project adımlarının gerçek bir implementasyonda nasıl göründüğü için Ünite 5'teki nanoGPT `CausalSelfAttention` koduna bak (aynı akış, artı causal mask).

### 3.4 Residual Connections & Layer Normalization

#### Residual Connections (Skip Connections)

- Her sublayer'dan (attention veya FFN) sonra, giriş verisi sublayer çıktısına doğrudan eklenir; normalizasyon bu toplamın üzerine uygulanır (**post-norm**, BERT ve orijinal Transformer).

$$
\text{output} = \text{LayerNorm}\big(x + \text{SubLayer}(x)\big)
$$

- Bu mekanizma iki kritik amaç sunar:
  1. **Knowledge Preservation:** Orijinal input bilgisi her zaman korunur; bu, modelin katman sayısı arttıkça yararlı feature'ları kaybetmesini engeller.
  2. **Vanishing Gradient Mitigation:** Gradyanlar, backpropagation sırasında bu "kısa yollar" üzerinden doğrudan akabilir; bu da 12 ve üzeri katmanlı derin ağlardaki vanishing gradient (gradyan sönümlenmesi) sorununu hafifletir.
- Bunu şöyle düşün: Residual connections, derin bir mimari içinde verinin bozulmadan akabileceği yüksek hızlı bir matematiksel otoyol gibidir; bu sayede en alttaki temel bilgi en üstteki katmanlara kadar taşınabilir.

![Encoder #1: Self-Attention, Add & Normalize, Feed Forward, Add & Normalize; kesikli çizgiler residual bağlantılar](../../../LLM/fig/p029_0.png)

#### Layer Normalization

- Eğitimi (training) stabilize eder.
- Bunu, her token'ın temsilinin içindeki aktivasyonları normalize ederek yapar:

$$
\hat{x} = \frac{x - \mu}{\sqrt{\sigma^2 + \epsilon}} \qquad \text{LayerNorm}(x) = \gamma \odot \hat{x} + \beta
$$

  - $\mu$ (mean) ve $\sigma$ (standard deviation), **her bir token'ın kendi feature dimension'ı** üzerinden (768 değer üzerinden) hesaplanır; batch'teki diğer örneklere bakılmaz (BatchNorm'dan farkı).
  - $\epsilon$: sıfıra bölmeyi önleyen küçük sabit; $\gamma, \beta$: öğrenilen ölçek ve kaydırma parametreleri.
- Attention çıktılarının aşırı büyümesi durumunda oluşabilecek **gradient explosion** (gradyan patlaması) riskini azaltır ve çok daha derin modellerin eğitilmesini (deeper models training) mümkün kılar.

### 3.5 The Feed-Forward Network (FFN)

- Her bir encoder layer, token bazlı çalışan (**position-wise**) bir FFN katmanı içerir; bu yapı iki lineer transformasyon ve aradaki bir **GELU** activation fonksiyonundan oluşur (orijinal Transformer'da ReLU, BERT'te GELU).

$$
\text{FFN}(x) = W_2 \cdot \text{GELU}(W_1 x + b_1) + b_2
$$

- İlk katman temsili genişletir (**expand**); BERT-Base modelinde 768 boyutundan 3072 boyutuna ($4\times$) bir sıçrama yapılır.
- İkinci katman bu genişletilmiş bilgiyi tekrar orijinal boyuta (3072'den 768'e) geri yansıtır (**project back**).
- Self-attention mekanizması kelimeler arası "iletişimi" (**communication**) ve bağlam toplamayı sağlarken, FFN bu toplanan malzemeyi her bir token içinde işleyerek anlamlı çıktılara dönüştürme, yani "hesaplama" (**computation**) görevini yürütür.

![BERT encoder layer akışı: Linear Projections Q,K,V → Scaled Dot-Product (12 head × 64) → Concatenate → Output Projection → Add + LayerNorm1 → Linear1 (768→3072) → GELU → Linear2 (3072→768) → Add + LayerNorm2](../../../LLM/fig/p031_0.png)

#### Neden FFN'e ihtiyacımız var?

| | Self-Attention | Feed-Forward Network |
|---|---|---|
| Role | Communication between tokens | Computation within each token |
| Operation | Weighted average of V vectors (linear) | Two linear layers + GELU (nonlinear) |
| Analogy | Gathering ingredients from neighbors | Cooking those ingredients into a dish |
| Limitation | Cannot create features absent in V | No cross-token interaction |

- Attention mekanizması token temsillerini bağlamı kullanarak güncellese de, sadece mevcut **value vector**'lerin ağırlıklı ortalamasını (**weighted average**) alabilir.
- Bu işlem (attention ağırlıkları sabitlendikten sonra) matematiksel olarak bir **linear combination** olduğu için mevcut temsilleri harmanlar ancak temelden yeni özellikler (**fundamentally new features**) oluşturamaz.
- **Boya analojisi:** Elinde kırmızı ve mavi boya olduğunu düşün; Attention bunları istediğin oranda karıştırabilir (mor tonları) ancak asla yeşil boya elde edemez.
- FFN katmanı ise içindeki doğrusal olmayan (**nonlinear**) GELU activation fonksiyonu sayesinde o "yeşil" rengi, yani giriş verilerinin herhangi bir basit karışımından niteliksel olarak farklı olan yeni temsilleri üretebilir.

#### FFN = key-value memory

- Araştırmalar (Geva et al., 2021), FFN katmanlarının model içerisinde birer **key-value memory** ünitesi gibi çalışarak bilgiyi sakladığını ve işlediğini göstermektedir.
- İlk linear layer (BERT-Base'de 768 → 3072), girişteki veriyi tarayarak 3.072 ara nöronun her birine karşılık gelen öğrenilmiş **activation pattern**'lerden eşleşenleri yakalar; bu aşama verinin hangi "anahtarlarla" (**keys**) eşleştiğini bulma sürecidir.
- GELU activation fonksiyonu, bu süreçte hangi örüntülerin "ateşleneceğine" karar veren bir **soft gate** (esnek kapı) görevi üstlenir.
- Son aşamada ikinci linear layer (3072 → 768), aktifleşen bu bilgileri tekrar modelin anlayacağı **output representations** formuna haritalayarak, yani "değerleri" (**values**) geri döndürerek süreci tamamlar.
- FFN içindeki binlerce ara nöronun her biri, modelin dünyayı anlamlandırmak için kullandığı spesifik birer **learned fact** veya **transformation rule** (dönüşüm kuralı) barındırır; bu yüzden modelin **parametric memory** yükünün büyük çoğunluğu bu katmanlardadır (parametrelerin kabaca üçte ikisi FFN'dedir).
- Bu zarafet sayesinde, model sadece kelimeleri birbirine karıştırmakla kalmaz; her adımda devasa bir bilgi bankasını da sorgulamış olur.
- Özetle: Self-attention kelimeler arası etkileşimi ve bağlam toplamayı (communication) sağlarken, FFN bu bağlamı her token bazında işleyerek anlamlı özellikler inşa etme (computation) görevini yürütür.
- Bu iki yapının üst üste binmesi (**stacking**), modelin her katmanda bir önceki katmanın FFN tarafından dönüştürülmüş temsillerinden yeniden bağlam toplamasını ve giderek daha **complex features** inşa etmesini sağlar.

FFN'in gerçek kodu için Ünite 5'teki nanoGPT `MLP` sınıfına bak (`c_fc`: 768 → 3072, GELU, `c_proj`: 3072 → 768).

### 3.6 Encoder layer'ın kesin sırası (exact sequence)

Her encoder layer, BERT mimarisinde şu sırayı takip eder:

1. **Multi-Head Self-Attention:** Q, K, V projeksiyonları yapılır, 12 paralel kafa çalıştırılır, çıktılar uç uca eklenir (concatenate) ve $W^O$ output projection ile çarpılır.
2. **Residual Connection + LayerNorm_1:** Giriş verisi attention çıktısına eklenir ve sonuç normalize edilir.
3. **Feed-Forward Network:** Veri önce 768'den 3072 boyuta genişletilir (Linear_1), GELU uygulanır ve tekrar 768 boyuta indirilir (Linear_2).
4. **Residual Connection + LayerNorm_2:** FFN girişi tekrar çıktıya eklenir ve son bir normalizasyon yapılır.

```python
import torch.nn as nn

class BertStyleEncoderLayer(nn.Module):
    def __init__(self, hidden=768, heads=12, ffn=3072, p=0.1):
        super().__init__()
        self.attn = nn.MultiheadAttention(hidden, heads, dropout=p, batch_first=True)
        self.ln1 = nn.LayerNorm(hidden, eps=1e-12)
        self.ffn = nn.Sequential(nn.Linear(hidden, ffn), nn.GELU(), nn.Linear(ffn, hidden))
        self.ln2 = nn.LayerNorm(hidden, eps=1e-12)
        self.drop = nn.Dropout(p)

    def forward(self, x, key_padding_mask=None):
        a, _ = self.attn(x, x, x, key_padding_mask=key_padding_mask)   # 1) MHA
        x = self.ln1(x + self.drop(a))                                  # 2) Add & Norm
        f = self.ffn(x)                                                 # 3) FFN
        return self.ln2(x + self.drop(f))                               # 4) Add & Norm
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (post-norm sırayı göstermek için; gerçek `BertLayer` Hugging Face Transformers'ta `BertAttention` / `BertIntermediate` / `BertOutput` modüllerine bölünmüştür).

### 3.7 BERT'in pre-training görevleri

- BERT modelinin eğitimi (pre-training) iki ayrı **self-supervised task** kullanılarak gerçekleştirilir; bu görevler modelin dili çok derin ve çift yönlü (bidirectional) bir şekilde anlamasını sağlar.

#### Masked Language Model (MLM)

- Giriş token'larının **%15**'i rastgele seçilir ve modelden bu pozisyonlardaki orijinal kelimeyi tahmin etmesi beklenir.
  - Seçilen token'ların %80'i `[MASK]` ile değiştirilir, %10'u rastgele bir token ile değiştirilir, %10'u olduğu gibi bırakılır (Devlin et al., 2019). Sebep: fine-tuning sırasında `[MASK]` token'ı hiç görülmez; bu karışım pre-training ile fine-tuning arasındaki uyumsuzluğu azaltır.
- Model bu tahmini yaparken kelimenin hem sağındaki hem de solundaki bağlamı kullandığı için zengin **context-aware representations** geliştirir.
- Örneğin "[CLS] Istanbul is a great [MASK] [SEP]" cümlesinde BERT; "city" (0.9), "place" (0.1) gibi olasılıklar üreterek boşluğu doldurmaya çalışır.

```python
from transformers import pipeline


pipeline = pipeline(
    task="fill-mask",
    model="google-bert/bert-base-uncased",
    device=0
)
pipeline("Plants create [MASK] through a process known as photosynthesis.")
```

> Kaynak: [BERT](https://huggingface.co/docs/transformers/model_doc/bert) — Hugging Face Transformers, [`docs/source/en/model_doc/bert.md#L40-L50`](https://github.com/huggingface/transformers/blob/7244d1e8328506e650b7d40a28312dcf29d77594/docs/source/en/model_doc/bert.md?plain=1#L40-L50) (`device=0` GPU içindir; CPU'da bu argümanı kaldır)

Aynı işin `AutoModelForMaskedLM` ile elle yapılışı:

```python
import torch

from transformers import AutoModelForMaskedLM, AutoTokenizer


tokenizer = AutoTokenizer.from_pretrained(
    "google-bert/bert-base-uncased",
)
model = AutoModelForMaskedLM.from_pretrained(
    "google-bert/bert-base-uncased",
    device_map="auto",
    attn_implementation="sdpa"
)
inputs = tokenizer(
    "Plants create [MASK] through a process known as photosynthesis.", return_tensors="pt"
).to(model.device)

with torch.no_grad():
    outputs = model(**inputs)
    predictions = outputs.logits

masked_index = torch.where(inputs['input_ids'] == tokenizer.mask_token_id)[1]
predicted_token_id = predictions[0, masked_index].argmax(dim=-1)
predicted_token = tokenizer.decode(predicted_token_id)

print(f"The predicted token is: {predicted_token}")
```

> Kaynak: [BERT](https://huggingface.co/docs/transformers/model_doc/bert) — Hugging Face Transformers, [`docs/source/en/model_doc/bert.md#L55-L80`](https://github.com/huggingface/transformers/blob/7244d1e8328506e650b7d40a28312dcf29d77594/docs/source/en/model_doc/bert.md?plain=1#L55-L80) (uyarlanmıştır: yalnızca 100 karakteri aşan `tokenizer(...)` satırı bölündü)

#### Next Sentence Prediction (NSP)

- Modele A ve B gibi iki cümle verilir ve B cümlesinin gerçek metinde A'yı takip edip etmediği (`is_next` veya `not_next`) sorulur (örneklerin %50'si gerçek ardışık cümle, %50'si rastgele cümledir).
- Bu işlem için başlangıçtaki `[CLS]` token'ının final temsili kullanılır; çünkü bu token tüm dizinin bilgisini özetleyecek şekilde eğitilmiştir.
- Sonraki çalışmalar (RoBERTa; Liu et al., 2019) NSP'nin katkısının sınırlı olduğunu, kaldırılınca performansın düşmediğini göstermiştir; bu yüzden yeni encoder'ların çoğu NSP kullanmaz.

#### Design reasoning sorusu

- Soru: Eğer modelden FFN katmanını tamamen çıkarıp sadece Attention katmanlarını bıraksaydık, modelin "bank" kelimesinin bir nehir kıyısı mı yoksa finansal bir kurum mu olduğunu anlamlandırma yeteneği "boya analojisi" üzerinden nasıl kısıtlanırdı?
- Kısa cevap: Attention "river", "water" gibi komşuların value vektörlerini "bank" temsiline belli oranlarda **karıştırabilir** (kırmızı + mavi = mor tonları), ama bu karışımdan "bu bağlamda bank = nehir kıyısı" gibi niteliksel olarak **yeni bir feature** (yeşil) üretemez; çünkü yaptığı iş value'ların lineer kombinasyonudur. Toplanan ipuçlarını nonlinear biçimde yeni bir anlama dönüştüren ve parametric memory'deki bilgiyi getiren kısım FFN'dir. FFN olmadan katmanlar üst üste dizilse de model yalnızca karışım oranlarını değiştirir; ifade gücü ciddi biçimde düşer.

### Sık yapılan hatalar / sınav tuzakları

- Softmax'ı yanlış boyutta almak: her query'nin key'ler üzerindeki dağılımı için `dim=-1` olmalı; `dim=0` batch boyutunu karıştırır.
- $\sqrt{d_k}$'yı $d_{\text{model}}$ üzerinden hesaplamak: ölçek **head başına boyut** ile yapılır (BERT-Base'te $\sqrt{64} = 8$).
- Q, K, V'nin "öğrenilen" şeyler olduğunu söylemek: öğrenilen $W^Q, W^K, W^V$'dir; q, k, v her forward pass'te hesaplanır.
- Multi-head'i "12 kat daha fazla parametre" sanmak: toplam boyut aynıdır (12 × 64 = 768); kafalar boyutu paylaşır.
- Concatenate'ten sonra $W^O$'yu unutmak; view/reshape yaparken `transpose(1, 2).contiguous()` adımını atlamak.
- BERT'te sıra **post-norm**'dur: `LayerNorm(x + SubLayer(x))`. Modern LLM'lerdeki pre-norm ile karıştırma (Ünite 9).
- MLM'de %15'in hepsinin `[MASK]` olduğunu sanmak: 80/10/10 kuralı vardır.
- LayerNorm'un batch üzerinden ortalama aldığını sanmak: her token'ın kendi feature boyutu üzerinden alır.

### Endüstride

- Pratikte attention elle yazılmaz; `torch.nn.functional.scaled_dot_product_attention` çağrılır. Bu fonksiyon uygun donanımda FlashAttention gibi optimize kernel'leri otomatik seçer (Ünite 10).
- Hugging Face modellerinde `attn_implementation="sdpa"` (varsayılan) veya `"flash_attention_2"` ile attention backend'i seçilir.
- Attention ağırlıklarını incelemek için `output_attentions=True` verilir; BertViz gibi araçlarla kafa bazında görselleştirilir. Yorumlarken dikkat: attention ağırlığı tek başına "açıklama" değildir.

### Pratik

#### Araya Pratik 3: Self-Attention ve Multi-Head Attention

**03-A — Kısa Hatırlatma**

- Attention formülü: $\text{softmax}(QK^{\top} / \sqrt{d_k})\,V$.
- BERT-Base'te 768 hidden / 12 head = head başına 64 boyut.
- Softmax her query için key boyutunda, yani genellikle son boyutta yapılır.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | X embedding alınır | [U03-P1: ______] |
| 2 | Q, K, V projeksiyonları çıkar | [U03-P2: ______] |
| 3 | QK^T / sqrt(d_k) skoru hesaplanır | [U03-P3: ______] |
| 4 | Softmax attention weight üretir | [U03-P4: ______] |
| 5 | Weights x V context üretir | [U03-P5: ______] |

Cevap Anahtarı: P1=X; P2=Q/K/V; P3=scaled score; P4=softmax; P5=context / Z

**03-B — Kritik Kodlar (Boşluklu)**

```python
import torch

batch, heads, seq_len, d_k = 2, 12, 5, 64
Q = torch.randn(batch, heads, seq_len, d_k)
K = torch.randn(batch, heads, seq_len, d_k)
V = torch.randn(batch, heads, seq_len, d_k)

scores = torch.matmul([U03-01: ____________], K.transpose(-2, -1))
scores = scores / ([U03-02: ____________] ** 0.5)
mask = torch.ones(seq_len, seq_len)
scores = scores.masked_fill(mask == [U03-03: ____________], -1e9)
weights = torch.softmax(scores, dim=[U03-04: ____________])
context = torch.matmul(weights, [U03-05: ____________])
merged = context.transpose(1, 2).contiguous().view(
    batch, seq_len, [U03-06: ____________]
)
```

Cevap Anahtarı: U03-01=Q; U03-02=d_k; U03-03=0; U03-04=-1; U03-05=V; U03-06=heads*d_k veya 768

**03-C — Output / Davranış Tahmini**

```python
hidden = 768
heads = 12
print(hidden // heads)
print((2, heads, 5, hidden // heads))
```

Cevap Anahtarı: `64`; `(2, 12, 5, 64)`

**Kod Hatası ve Nedeni**

```python
weights = torch.softmax(scores, dim=0)
context = torch.matmul(weights, V)
```

Cevap Anahtarı: `dim=0` batch/head boyutunu karıştırır; her token'ın key'lere dağılımı için softmax son attention-score boyutunda (`dim=-1`) yapılmalı.

**03-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | Self-Attention ve Multi-Head Attention konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | Attention formülü: softmax(QK^T / sqrt(d_k))V. | | |
| 3 | Self-Attention ve Multi-Head Attention için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | Self-Attention ve Multi-Head Attention sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. Self-Attention ve Multi-Head Attention ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**03-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | ________: softmax(QK^T / sqrt(d_k))V. |
| 2 | BERT-Base'te 768 hidden / 12 head = head başına 64 boyut ________. |
| 3 | Softmax her query için key boyutunda, yani genellikle son boyutta yapılır ________. |
| 4 | Self-Attention ve Multi-Head Attention pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) Attention formülü; 2) kritik ifade; 3) kritik ifade; 4) scaled score

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Vaswani, A., et al. (2017). *Attention Is All You Need.* NeurIPS. [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding.* [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)
- He, K., Zhang, X., Ren, S., & Sun, J. (2016). *Deep Residual Learning for Image Recognition.* CVPR. [arXiv:1512.03385](https://arxiv.org/abs/1512.03385)
- Ba, J. L., Kiros, J. R., & Hinton, G. E. (2016). *Layer Normalization.* [arXiv:1607.06450](https://arxiv.org/abs/1607.06450)
- Hendrycks, D., & Gimpel, K. (2016). *Gaussian Error Linear Units (GELUs).* [arXiv:1606.08415](https://arxiv.org/abs/1606.08415)
- Geva, M., Schuster, R., Berant, J., & Levy, O. (2021). *Transformer Feed-Forward Layers Are Key-Value Memories.* EMNLP. [arXiv:2012.14913](https://arxiv.org/abs/2012.14913)
- Liu, Y., et al. (2019). *RoBERTa: A Robustly Optimized BERT Pretraining Approach.* [arXiv:1907.11692](https://arxiv.org/abs/1907.11692)
- Alammar, J. (2018). *The Illustrated Transformer.* [jalammar.github.io/illustrated-transformer](https://jalammar.github.io/illustrated-transformer/)
- PyTorch dokümantasyonu: [scaled_dot_product_attention](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html), [nn.MultiheadAttention](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html)
