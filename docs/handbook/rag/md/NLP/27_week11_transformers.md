---
course: NLP
course_title: "Natural Language Processing"
title: "Week 11 (devam) — Transformers and Self-Attention"
language: tr
source: NLP/27_week11_transformers.md
covers:
  - "*Attention is All You Need* ve NLP'de temsil öğrenmenin zaman çizelgesi."
  - "Static vs contextual embeddings (*it* örneği) ve attention sezgisi."
  - "Self-attention'ın formal tanımı: basit dot-product versiyonu → query / key / value ile gerçek attention head; $a_3$ hesabı adım adım."
  - "Multi-head attention, transformer block (residual + layer norm + feedforward), blokların stack'lenmesi ve language modeling head."
  - "Transformer parçaları ve türleri: encoder-only, decoder-only, encoder-decoder."
  - "PyTorch (`nn.MultiheadAttention`) ve nanoGPT'den attention + block kodu."
sections:
  - {line: 43, title: "Attention is All You Need"}
  - {line: 84, title: "Contextual embeddings"}
  - {line: 98, title: "Intuition of attention"}
  - {line: 111, title: "Formally — basit versiyon"}
  - {line: 126, title: "Actual attention head — query, key, value"}
  - {line: 207, title: "Multi-head attention"}
  - {line: 233, title: "Transformer block"}
  - {line: 294, title: "Transformer parts"}
  - {line: 306, title: "Transformer types"}
  - {line: 314, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 325, title: "Endüstride"}
  - {line: 331, title: "Pratik"}
  - {line: 342, title: "Kaynaklar"}
---

## Week 11 (devam) — Transformers and Self-Attention

**Bu bölümde:**

- *Attention is All You Need* ve NLP'de temsil öğrenmenin zaman çizelgesi.
- Static vs contextual embeddings (*it* örneği) ve attention sezgisi.
- Self-attention'ın formal tanımı: basit dot-product versiyonu → query / key / value ile gerçek attention head; $a_3$ hesabı adım adım.
- Multi-head attention, transformer block (residual + layer norm + feedforward), blokların stack'lenmesi ve language modeling head.
- Transformer parçaları ve türleri: encoder-only, decoder-only, encoder-decoder.
- PyTorch (`nn.MultiheadAttention`) ve nanoGPT'den attention + block kodu.

> Bu bölüm için öğrencinin kendi notu yok; içerik Week 11 slaytlarının "Transformers" kısmından (J&M Chapter 7 figürleri) yazıldı.

### Attention is All You Need

- **Transformer** (Vaswani et al., 2017): **attention** üzerine kurulu, "daha süslü bir feedforward network".
- Recurrence (RNN) yok; her token'ın temsili, diğer token'lara **attention** ile bakarak paralel hesaplanır.

#### Timeline

| Yıl | Gelişme |
|---|---|
| 1990 | Static word embeddings (LSA vb.) |
| 2003 | Neural language model (Bengio et al.) |
| 2008 | Multi-task learning (Collobert & Weston) |
| 2015 | Attention (Bahdanau et al. — MT için) |
| 2017 | Transformer |
| 2018 | Contextual word embeddings ve pretraining (ELMo, BERT, GPT) |
| 2019 | Prompting (GPT-2/GPT-3 ile) |

- Attention fikri Transformer'dan önce, **RNN encoder-decoder**'lı machine translation'da doğdu (Bahdanau et al., 2015). Decoder her hedef kelime $y_t$'yi üretirken tek bir sabit vektör yerine, encoder'ın tüm gizli durumlarının ağırlıklı ortalamasına bakıyor:

$$
c_t = \sum_{j=1}^{T} \alpha_{t,j}\, h_j, \qquad \alpha_{t,j} = \frac{\exp(e_{t,j})}{\sum_{k=1}^{T} \exp(e_{t,k})}, \qquad e_{t,j} = a(s_{t-1}, h_j)
$$

- $h_j$: bidirectional RNN'in $j$. kaynak kelimedeki temsili ($\overrightarrow{h}_j$ ve $\overleftarrow{h}_j$ birleşimi), $s_{t-1}$: decoder'ın önceki durumu, $a$: küçük bir feedforward ağ (alignment model), $c_t$: $t$. adımın context vektörü.

![Bahdanau attention: bidirectional RNN encoder'ın annotation'ları h_1..h_T, a_{t,1}..a_{t,T} ağırlıklarıyla toplanıp decoder state s_t'ye veriliyor.](../../../NLP/fig/nlpB_paper_bahdanau2015_fig1.png)

> Figür: Bahdanau, Cho & Bengio (2015), *Neural Machine Translation by Jointly Learning to Align and Translate*, Figure 1 — [arXiv:1409.0473](https://arxiv.org/abs/1409.0473)

![İngilizce→Fransızca çevirilerde öğrenilen attention ağırlıkları (alignment): çoğunlukla köşegen, ama "European Economic Area" → "zone économique européenne" kısmında sıra tersine dönüyor.](../../../NLP/fig/nlpB_paper_bahdanau2015_fig3.png)

> Figür: Bahdanau, Cho & Bengio (2015), Figure 3 — [arXiv:1409.0473](https://arxiv.org/abs/1409.0473)

- Figür 3'teki her hücre bir $\alpha_{t,j}$ (beyaz = yüksek ağırlık). Model hizalamayı (alignment) hiç etiket görmeden, sadece çeviri kaybından öğrendi; (a)'da sıfat-isim sırasının Fransızcada ters olduğunu kendiliğinden yakalıyor. Transformer bu fikri alıp recurrence'ı tamamen atıyor: attention'ı bir cümlenin **kendi içine** (self-attention) uyguluyor.

#### Big picture — stacked transformer blocks

- Input token'ları (*So long and thanks for*) → **input encoding** $E$ (token embedding + position embedding) → $x_1 \dots x_5$.
- $x$'ler **stacked transformer blocks**'tan geçer.
- En üstte **language modeling head** $U$: her pozisyonda **logits** → softmax → **next token** tahmini (*long, and, thanks, for, all*).

### Contextual embeddings

- **Word2Vec embedding'leri static!** Bir kelimenin tek bir embedding'i var; bağlam dikkate alınmıyor.
- Ama bir kelimenin anlam temsili **bağlama göre farklı** olmalı.
- **Contextual embeddings:** her kelime, çevresindeki kelimelere bağlı olarak her farklı anlamı için **farklı bir vektör** alır.
- Contextual embedding'leri hesaplamak için **attention** kullanılır.

Örnek:

- *The chicken did not cross the road because **it** ...* — *it* neyi temsil ediyor?
    - *... because it was too **tired**.* → *it* = chicken
    - *... because it was too **wide**.* → *it* = road
- *it* ya tavuğa ya yola referans veriyor; **static bir *it* embedding'i bunu temsil edemez**.

### Intuition of attention

- Komşu kelimelerin **hepsinden** bilgiyi **seçici olarak** birleştir.
- Bu bilgiyle kelimenin **contextual embedding**'ini kur.
- Bir kelime bazı komşulara diğerlerinden **daha çok "attend" eder** (dikkat eder).

![Self-attention dağılımı: layer $k+1$'deki *it* temsili, layer $k$'deki *chicken* ve *road*'a yüksek ağırlık veriyor — J&M Chapter 7](../../../NLP/fig/nlpB_attention_it.png)

#### Attention is left-to-right (causal)

- Language modeling (decoder) bağlamında self-attention **soldan sağa**dır: $a_i$ hesaplanırken sadece $x_1 \dots x_i$ görülür, gelecekteki token'lar görülmez (aksi hâlde model cevabı "kopya çeker").
- Self-attention layer'ı: $x_1 \dots x_5$ girer, $a_1 \dots a_5$ çıkar; $a_3$, $x_1, x_2, x_3$'e attend eder.

### Formally — basit versiyon

- Token embedding dizisi verildiğinde: $x_1, x_2, \dots, x_7, \dots, x_i$.
- $a_i$ üret: $x_1 \dots x_i$'nin **ağırlıklı toplamı**; ağırlıklar $x_i$'ye **benzerliklerine** göre.

$$
\text{score}(x_i, x_j) = x_i \cdot x_j
\qquad
\alpha_{ij} = \text{softmax}\big(\text{score}(x_i, x_j)\big)\ \ \forall j \le i
\qquad
a_i = \sum_{j \le i} \alpha_{ij}\, x_j
$$

- Dot product = benzerlik (Week 6'daki cosine'in normalize edilmemiş hâli); softmax ağırlıkları olasılığa çevirir (toplam 1).

### Actual attention head — query, key, value

Her vektör **3 ayrı rol** oynar:

- **Query:** şu an işlenen, önceki input'larla **karşılaştırılan** eleman.
- **Key:** mevcut elemanla benzerliği ölçülmek için **karşılaştırılan** önceki input.
- **Value:** önceki elemanın **ağırlıklandırılıp toplanan** değeri.

Bunu şöyle düşün: bir kütüphanede arama yapıyorsun — **query** aradığın şey, **key** kitapların etiketleri, **value** kitapların içeriği. Query'n hangi etiketlere benziyorsa o kitapların içeriğinden o kadar çok alıyorsun.

- Her $x_i$'yi bu rollere **projekte eden** matrisler:
    - query: $W^Q$, key: $W^K$, value: $W^V$
- $x_i$ ile önceki $x_j$'nin benzerliği: $q_i$ ile $k_j$'nin **dot product**'ı.
- $x_j$'leri toplamak yerine **$v_j$'leri** toplarız.

#### Final equations for one attention head

$$
\begin{aligned}
q_i &= x_i W^Q, \qquad k_j = x_j W^K, \qquad v_j = x_j W^V \\
\text{score}(x_i, x_j) &= \frac{q_i \cdot k_j}{\sqrt{d_k}} \\
\alpha_{ij} &= \text{softmax}\big(\text{score}(x_i, x_j)\big) \quad \forall j \le i \\
\text{head}_i &= \sum_{j \le i} \alpha_{ij}\, v_j \\
a_i &= \text{head}_i\, W^O
\end{aligned}
$$

- $\sqrt{d_k}$ ile bölme: $d_k$ büyükse dot product'lar çok büyür, softmax saturate olur ve gradient'ler küçülür (yine vanishing gradient!). Ölçekleme bunu önler.
- Matris formunda (tüm pozisyonlar paralel):

$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^{\top}}{\sqrt{d_k}} + M\right) V
$$

- $M$: causal **mask** (üst üçgen $-\infty$) → gelecekteki token'lar softmax'ta 0 ağırlık alır.

#### Calculate $a_3$ — adım adım

1. $x_1, x_2, x_3$ için **key, query, value** vektörlerini üret ($W^K, W^Q, W^V$ ile).
2. $x_3$'ün **query**'sini $x_1, x_2, x_3$'ün **key**'leriyle karşılaştır (dot product).
3. Skorları $\sqrt{d_k}$'ya **böl**.
4. **Softmax** ile $\alpha_{3,1}, \alpha_{3,2}, \alpha_{3,3}$ ağırlıklarına çevir.
5. Her **value** vektörünü ağırlığıyla çarp.
6. Ağırlıklı value vektörlerini **topla** → $a_3$ (self-attention çıktısı).

**Sayısal örnek:** $x_1 = [1, 0]$, $x_2 = [0, 1]$, $x_3 = [1, 1]$; basitlik için $W^Q = W^K = W^V = I$, $d_k = 2$.

| $j$ | $q_3 \cdot k_j$ | $/\sqrt{2}$ | $\alpha_{3j}$ |
|---|---|---|---|
| 1 | 1 | 0.707 | 0.248 |
| 2 | 1 | 0.707 | 0.248 |
| 3 | 2 | 1.414 | 0.503 |

$$
a_3 = 0.248 \cdot [1, 0] + 0.248 \cdot [0, 1] + 0.503 \cdot [1, 1] \approx [0.752,\ 0.752]
$$

- $x_3$ kendisine en çok benzediği için en çok kendine attend ediyor.

```python
import numpy as np

def causal_self_attention(X, Wq, Wk, Wv):
    Q, K, V = X @ Wq, X @ Wk, X @ Wv
    d_k = K.shape[-1]
    scores = Q @ K.T / np.sqrt(d_k)                      # (T, T)
    mask = np.triu(np.ones_like(scores), k=1).astype(bool)
    scores[mask] = -np.inf                               # gelecek token'ları gizle
    alpha = np.exp(scores - scores.max(axis=1, keepdims=True))
    alpha /= alpha.sum(axis=1, keepdims=True)            # satır bazında softmax
    return alpha @ V, alpha

X = np.array([[1., 0.], [0., 1.], [1., 1.]])
I = np.eye(2)
A, alpha = causal_self_attention(X, I, I, I)
print(alpha[2])   # [0.248 0.248 0.503]
print(A[2])       # [0.752 0.752]
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (çıktılar hesaplanarak doğrulandı).

### Multi-head attention

- **Çok sayıda attention head!** Her head bağlama **farklı amaçlarla** attend ediyor olabilir (biri sözdizimsel ilişkilere, biri coreference'a, biri yakın komşulara...).
- Her head'in kendi $W^Q_c, W^K_c, W^V_c$ matrisleri var; çıktılar **concatenate** edilip $W^O$ ile tekrar $d$ boyutuna projekte edilir:

$$
\text{MultiHead}(X) = (\text{head}_1 \oplus \text{head}_2 \oplus \dots \oplus \text{head}_h)\, W^O
$$

![Solda scaled dot-product attention (MatMul → Scale → opsiyonel Mask → SoftMax → V ile MatMul), sağda h adet paralel attention'ın Concat ve Linear ile birleştirildiği multi-head attention.](../../../NLP/fig/nlpB_paper_vaswani2017_fig2.png)

> Figür: Vaswani et al. (2017), *Attention Is All You Need*, Figure 2 — [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)

- Soldaki kutu, yukarıdaki $\text{softmax}(QK^{\top}/\sqrt{d_k} + M)V$ denkleminin birebir çizimi ("Mask (opt.)" = causal mask $M$). Sağdaki kutu ise her head için ayrı Linear ($W^Q_c, W^K_c, W^V_c$) projeksiyonlarını, sonra Concat ve son Linear'ı ($W^O$) gösteriyor. Paper'da $h = 8$ head ve $d_k = d/h = 64$.

PyTorch'ta hazır katman:

```python
>>> multihead_attn = nn.MultiheadAttention(embed_dim, num_heads)
>>> attn_output, attn_output_weights = multihead_attn(query, key, value)
```

> Kaynak: [torch.nn.MultiheadAttention — PyTorch docs](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html) — [pytorch/pytorch, torch/nn/modules/activation.py, L1154-L1155](https://github.com/pytorch/pytorch/blob/9735b7ff1165f4c73ffcb22b526645e27a8bf44e/torch/nn/modules/activation.py#L1154-L1155)

- Self-attention için `query = key = value = x`; causal LM için `attn_mask` ile üst üçgen maskelenir.

### Transformer block

![Transformer block (pre-norm): $x_i$ → Layer Norm → MultiHead Attention → (+ residual) → Layer Norm → Feedforward → (+ residual) → $h_i$ — J&M Chapter 7](../../../NLP/fig/nlpB_transformer_block.png)

$$
\begin{aligned}
t^1_i &= \text{LayerNorm}(x_i) \\
t^2_i &= \text{MultiHeadAttention}(t^1_i,\ [t^1_1, \dots, t^1_N]) \\
t^3_i &= t^2_i + x_i \\
t^4_i &= \text{LayerNorm}(t^3_i) \\
t^5_i &= \text{FFN}(t^4_i) \\
h_i &= t^5_i + t^3_i
\end{aligned}
$$

- **Residual stream:** her token'ın vektörü yukarı doğru akan bir "akış"; attention ve FFN bu akışa **ekleme** yapar ($+$). Residual bağlantılar derin ağlarda gradient akışını kolaylaştırır.
- **Layer norm:** vektörü ortalama 0, varyans 1 olacak şekilde normalize edip öğrenilen $\gamma, \beta$ ile ölçekler: $\text{LayerNorm}(x) = \gamma \frac{x - \mu}{\sigma} + \beta$.
- **FFN:** her pozisyona ayrı ayrı (position-wise) uygulanan 2-layer feedforward network: $\text{FFN}(x) = \text{ReLU}(xW_1 + b_1)W_2 + b_2$ (genelde hidden boyutu $4d$).
- Attention, token'lar **arası** bilgi taşıyan tek bileşen; FFN ve layer norm her token'a **tek başına** uygulanır.

#### A transformer is a stack of blocks

- Block 1 → Block 2 → ... : her bloğun input ve output vektörleri **aynı boyutta $d$**, bu yüzden bloklar üst üste konabilir (GPT-2 small: 12 blok, $d = 768$, 12 head).

nanoGPT'den aynı yapı (pre-norm, GPT-2 tarzı):

```python
class Block(nn.Module):

    def __init__(self, config):
        super().__init__()
        self.ln_1 = LayerNorm(config.n_embd, bias=config.bias)
        self.attn = CausalSelfAttention(config)
        self.ln_2 = LayerNorm(config.n_embd, bias=config.bias)
        self.mlp = MLP(config)

    def forward(self, x):
        x = x + self.attn(self.ln_1(x))
        x = x + self.mlp(self.ln_2(x))
        return x
```

> Kaynak: [karpathy/nanoGPT — model.py, `Block`](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L94-L106)

- `forward`'daki iki satır, yukarıdaki 6 denklemin birebir karşılığı ($t^3 = x + \text{attn}(\text{LN}(x))$, $h = t^3 + \text{FFN}(\text{LN}(t^3))$).

nanoGPT'nin `CausalSelfAttention` içindeki "manual" attention (Flash Attention yokken çalışan yol):

```python
            # manual implementation of attention
            att = (q @ k.transpose(-2, -1)) * (1.0 / math.sqrt(k.size(-1)))
            att = att.masked_fill(self.bias[:,:,:T,:T] == 0, float('-inf'))
            att = F.softmax(att, dim=-1)
            att = self.attn_dropout(att)
            y = att @ v # (B, nh, T, T) x (B, nh, T, hs) -> (B, nh, T, hs)
```

> Kaynak: [karpathy/nanoGPT — model.py, `CausalSelfAttention.forward`](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L66-L71)

- `self.bias` burada alt üçgen (tril) maske; `== 0` olan yerler (gelecek) $-\infty$ yapılıyor. $QK^\top / \sqrt{d_k}$ → mask → softmax → $\times V$: formülün kendisi. `q, k, v` tek bir `c_attn` Linear katmanından ($W^Q, W^K, W^V$ birleşik) çıkıyor ve `n_head` parçaya bölünüyor (multi-head).

### Transformer parts

- **Encoder:** input'un bir **temsilini** oluşturur — input'tan **anlama (understanding)**. Attention **bidirectional** (her token tüm token'ları görür).
- **Decoder:** encoder'ın temsili ve diğer input'larla (önceki ürettiği token'lar) **output üretir**. Attention **causal** (soldan sağa); encoder-decoder'da ayrıca encoder çıktısına **cross-attention** yapar.

![Orijinal Transformer: solda N× encoder bloğu (multi-head attention + feed forward, her birinin ardından Add & Norm), sağda N× decoder bloğu (masked multi-head self-attention, encoder çıktısına cross-attention, feed forward); en üstte Linear + Softmax.](../../../NLP/fig/nlpB_paper_vaswani2017_fig1.png)

> Figür: Vaswani et al. (2017), *Attention Is All You Need*, Figure 1 — [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)

- Figürde soldaki yığın **encoder** (bidirectional self-attention), sağdaki yığın **decoder**: alttaki *Masked* Multi-Head Attention causal self-attention, ortadaki Multi-Head Attention ise encoder çıktısına bakan **cross-attention** (soldan gelen ok). Paper'da $N = 6$.
- Dikkat: orijinal Transformer **post-norm** (Add & Norm, alt katmanın **sonrasında**: $\text{LayerNorm}(x + \text{Sublayer}(x))$); yukarıda J&M'den verdiğimiz blok ise günümüz LLM'lerinde yaygın olan **pre-norm** varyantı. Decoder-only modeller (GPT) bu figürün sadece sağ yarısını, cross-attention olmadan kullanır.

### Transformer types

| Tür | Ne için? | Örnek görevler | Örnek modeller |
|---|---|---|---|
| **Encoder-only** | Input'tan anlama gerektiren görevler; üretim yok | Named-entity recognition, sentence classification | BERT, RoBERTa, XLM-R |
| **Decoder-only** | Sadece üretken (generative) görevler | Text generation | GPT ailesi, Llama |
| **Encoder-decoder (seq2seq)** | Input bilgisine ihtiyaç duyan üretken görevler | Machine translation (summarization) | Orijinal Transformer, T5, BART |

### Sık yapılan hatalar / sınav tuzakları

- **Static vs contextual:** Word2Vec/GloVe'da *bank*'in tek vektörü var; Transformer'da her geçişte farklı.
- Attention skorunda **query**, mevcut token'ınki; **key**'ler karşılaştırılan token'larınki; toplanan şey **value**'lar ($x$'ler değil).
- $\sqrt{d_k}$'ya bölmeyi **softmax'tan önce** yap.
- Softmax **$j$ üzerinden** (aynı query'nin tüm key'leri) alınır; satır toplamı 1.
- Decoder'da **causal mask**: $a_i$ hesaplanırken $j > i$ yok. Encoder'da mask yok.
- Residual'da toplanan şey **norm'dan önceki** $x$ (pre-norm bloklarda).
- Multi-head'de head çıktıları **concat + $W^O$**, ortalama değil.
- Self-attention karmaşıklığı dizi uzunluğuna göre **$O(n^2)$** (her token her token'a bakar) — uzun context'lerin pahalı olmasının sebebi.

### Endüstride

- Hemen hemen tüm modern NLP sistemleri Transformer tabanlı: arama (encoder embedding'leri), sınıflandırma/NER (fine-tuned encoder), chatbot/LLM (decoder-only), çeviri (encoder-decoder veya LLM).
- Pratikte attention elle yazılmaz: `torch.nn.functional.scaled_dot_product_attention` (FlashAttention kernel'leri), Hugging Face `transformers`, vLLM (PagedAttention) gibi optimize uygulamalar kullanılır.
- Uzun context için: RoPE/ALiBi pozisyon kodlamaları, grouped-query attention (GQA), KV-cache, sliding-window attention.

### Pratik

- **Soru:** $x_1 = [1, 0]$, $x_2 = [0, 1]$, $x_3 = [1, 1]$, $W^Q = W^K = W^V = I$, $d_k = 2$ için causal $a_3$'ü hesapla.
    - **Cevap:** skorlar $[0.707, 0.707, 1.414]$, $\alpha = [0.248, 0.248, 0.503]$, $a_3 \approx [0.752, 0.752]$.
- **Soru:** Aynı örnekte $a_1$ nedir?
    - **Cevap:** causal attention'da $x_1$ sadece kendine bakar: $\alpha_{11} = 1$, $a_1 = v_1 = [1, 0]$.
- **Soru:** NER, makine çevirisi ve hikâye üretimi için hangi transformer türü uygundur?
    - **Cevap:** NER → encoder-only; çeviri → encoder-decoder; hikâye üretimi → decoder-only.
- **Soru:** *The chicken did not cross the road because it was too wide* cümlesinde static embedding neden yetersiz?
    - **Cevap:** *it*'in tek vektörü var; *road*'a referans verdiğini bağlamdan (*wide*) ancak contextual temsil yakalayabilir.

### Kaynaklar

- Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention Is All You Need. NeurIPS. [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- Bahdanau, D., Cho, K., & Bengio, Y. (2015). Neural Machine Translation by Jointly Learning to Align and Translate. ICLR. [arXiv:1409.0473](https://arxiv.org/abs/1409.0473)
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 7 "Transformers and Pretraining" ve Chapter 9 "Masked Language Models". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/)
- Voita, L. [NLP Course For You](https://lena-voita.github.io/nlp_course.html) (slaytta önerilen).
- Hugging Face LLM Course, [How do Transformers work?](https://huggingface.co/learn/nlp-course/en/chapter1/4) (slaytta önerilen).
- [karpathy/nanoGPT](https://github.com/karpathy/nanoGPT); [torch.nn.MultiheadAttention](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html)
