---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 5 — GPT ve Decoder-Only Mimari"
language: tr
source: LLM/05_gpt_decoder.md
covers:
  - "Auto-Encoder (BERT) vs Auto-Regressive (GPT); \"Generative Pre-trained Transformer\" adının anlamı"
  - "GPT-2'nin decoder bloğu, byte-level BPE tokenization, WTE + WPE embedding'leri"
  - "Masked (causal) self-attention ve üçgen mask; GPT-2 self-attention'ın 6 adımı (nanoGPT koduyla)"
  - "Generation parametreleri: temperature, top-k, top-p, num_beams, do_sample; greedy vs beam search"
  - "GPT-2 → GPT-3 → InstructGPT / GPT-3.5; X-shot learning"
  - "Araya Pratik 4 (cevap anahtarlı)"
sections:
  - {line: 44, title: "5.1 GPT nedir?"}
  - {line: 71, title: "5.2 Decoder yapısı"}
  - {line: 85, title: "5.3 GPT — Byte-Level Tokenization"}
  - {line: 101, title: "5.4 GPT — Embedding Layer"}
  - {line: 133, title: "5.5 Self-Attention vs Masked Self-Attention"}
  - {line: 173, title: "5.6 Deep Dive into GPT-2 Attention (adım adım)"}
  - {line: 290, title: "5.7 Bazı önemli generation parametreleri"}
  - {line: 384, title: "5.8 Pre-training of GPT (GPT-2)"}
  - {line: 389, title: "5.9 Bias in GPT"}
  - {line: 393, title: "5.10 X-shot Learning with GPT"}
  - {line: 409, title: "5.11 GPT-3"}
  - {line: 415, title: "5.12 InstructGPT ve GPT-3.5"}
  - {line: 425, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 435, title: "Endüstride"}
  - {line: 442, title: "Pratik"}
  - {line: 540, title: "Kaynaklar"}
---

## Ünite 5 — GPT ve Decoder-Only Mimari

**Bu bölümde:**

- Auto-Encoder (BERT) vs Auto-Regressive (GPT); "Generative Pre-trained Transformer" adının anlamı
- GPT-2'nin decoder bloğu, byte-level BPE tokenization, WTE + WPE embedding'leri
- Masked (causal) self-attention ve üçgen mask; GPT-2 self-attention'ın 6 adımı (nanoGPT koduyla)
- Generation parametreleri: temperature, top-k, top-p, num_beams, do_sample; greedy vs beam search
- GPT-2 → GPT-3 → InstructGPT / GPT-3.5; X-shot learning
- Araya Pratik 4 (cevap anahtarlı)

### 5.1 GPT nedir?

| | Model tipi | Ne yapar |
|---|---|---|
| BERT | **Auto-Encoder** model | Bozulmuş (maskelenmiş) girdiyi yeniden kurar; çift yönlü bakar |
| GPT | **Auto-Regressive** model | Bir sonraki token'ı önceki token'lardan tahmin eder; sadece sola bakar |

GPT'nin adı üç parçadan oluşur:

- **Generative:** Auto-regressive bir modeldir; next token'ı önceki token'lardan tahmin ederek metin üretir.
- **Pre-trained:** Decoder çok büyük miktarda veriyle (huge amount of data) önceden eğitilir.
- **Transformer:** Decoder'lar hâlâ meşhur Transformer mimarisini kullanır (Vaswani et al., 2017).

Auto-regressive üretimin olasılık formülü (zincir kuralı):

$$
P(x_1, \dots, x_T) = \prod_{t=1}^{T} P(x_t \mid x_1, \dots, x_{t-1})
$$

- $x_t$: $t$. token. Model her adımda yalnızca **önceki** token'lara koşullu bir dağılım üretir; eğitimde loss bu olasılıkların negatif log'unun ortalamasıdır (cross-entropy).

İlk GPT paper'ının (Radford et al., 2018) figürü bu tarifin ilk hâlini gösterir: solda 12 katmanlı, **masked** self-attention kullanan decoder bloğu ve iki hedef (text prediction = next-token, task classifier); sağda bu tek modelin farklı görevlere nasıl uyarlandığı. Görevler Start / Delim / Extract token'larıyla tek bir diziye çevrilir ve sona sadece bir Linear katman eklenir (BERT'in task head mantığının decoder'lı öncülü).

![GPT-1: (sol) Transformer decoder mimarisi ve eğitim hedefleri; (sağ) classification, entailment, similarity ve multiple choice görevleri için girdi dönüşümleri.](../../../LLM/fig/paper_radford2018_fig1.png)

> Figür: Radford et al. (2018), *Improving Language Understanding by Generative Pre-Training*, Figure 1 — [OpenAI PDF](https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf)

### 5.2 Decoder yapısı

Orijinal Transformer'ın decoder yapısı şöyledir (normalizasyon detayı dışında):

![Sol: BERT = Transformer'ın encoder yığını. Sağ: GPT = decoder yığını (Masked Multi-Head Attention, encoder-decoder attention, Feed Forward)](../../../LLM/fig/p042_0.png)

- Orijinal Transformer decoder bloğunda üç alt katman var: **Masked Self-Attention**, **Encoder-Decoder (cross) Attention**, **Feed Forward Neural Network**.

![Orijinal Transformer decoder bloğu: Masked Self-Attention, Encoder-Decoder Self-Attention, FFNN](../../../LLM/fig/p043_0.png)

- **GPT-2 ikinci attention katmanını (encoder-decoder attention) kullanmaz**, çünkü ortada encoder yok. Sadece decoder bloklarını üst üste dizer; her blok = Masked Self-Attention + FFNN.

![GPT-2: sadece decoder bloklarından oluşan Transformer-Decoder; "<s> robot must obey" girdisinden sonraki kelime "orders" tahmin ediliyor](../../../LLM/fig/p043_1.png)

### 5.3 GPT — Byte-Level Tokenization

- GPT-2, **Byte Pair Encoding (BPE)** ile vocabulary'den token yaratır; byte seviyesinde çalıştığı için hiçbir karakter "unknown" kalmaz. GPT-2 vocabulary'si **50,257** token'dır (256 byte token + 50,000 merge + `<|endoftext|>`).
- `Ġ` özel bir karakterdir: token'dan **önceki boşluğu** temsil eder. Yani `"Ġworld"` = `" world"`. Kelime başı ile kelime içi parçaları böyle ayırt edilir.

```python
from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("gpt2")
print(tok.tokenize("Hello world, tokenization"))
# 'Ġ' ile başlayan parçalar: önünde boşluk olan token'lar (örn. 'Ġworld')
print(len(tok))   # 50257
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 5.4 GPT — Embedding Layer

Token'lara art arda uygulanan 2 embedding tablosu vardır:

- **Word Token Embeddings (WTE):** Context-free anlamları taşır; vocabulary kadar (~50K) vektör vardır. Learnable'dır.
- **Word Position Embeddings (WPE):** Position bilgisini taşır; context size kadar (GPT-2'de 1024) satırı vardır. GPT-2'de bu da **learnable**'dır (orijinal Transformer'daki sabit sinüs/kosinüs encoding'den farklı olarak).

![WPE tablosu: context size 1024 satır; embedding size 768 (small) / 1024 (medium) / 1280 (large) / 1600 (extra large)](../../../LLM/fig/p044_0.png)

- Bloğa giren vektör = token embedding + positional embedding. Görseldeki **sarı kutu** = `<s>` token embedding'i + 1. pozisyonun positional encoding'i.

![Sarı vektör (token + position) 12 decoder bloğundan geçiyor; her bloğun çıktısı bir sonrakine giriyor](../../../LLM/fig/p044_1.png)

- En üstteki (12. decoder) çıktı vektörü, token embedding matrisiyle çarpılır → her vocabulary kelimesi için bir skor (**logits**) çıkar → bu olasılıklara göre bir output token seçilir (sample). GPT-2'de bu çarpımda WTE matrisinin kendisi kullanılır (**weight tying**).

![Decoder #12 çıktısı × Token Embeddings = logits; olasılığa göre "The" seçiliyor](../../../LLM/fig/p044_2.png)

nanoGPT'de WTE, WPE ve weight tying:

```python
        self.transformer = nn.ModuleDict(dict(
            wte = nn.Embedding(config.vocab_size, config.n_embd),
            wpe = nn.Embedding(config.block_size, config.n_embd),
            drop = nn.Dropout(config.dropout),
            h = nn.ModuleList([Block(config) for _ in range(config.n_layer)]),
            ln_f = LayerNorm(config.n_embd, bias=config.bias),
        ))
        self.lm_head = nn.Linear(config.n_embd, config.vocab_size, bias=False)
```

> Kaynak: [karpathy/nanoGPT — model.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L126-L133) — `model.py`, satır 126–133; weight tying satır 138'de: `self.transformer.wte.weight = self.lm_head.weight`

### 5.5 Self-Attention vs Masked Self-Attention

- BERT'ten farklı olarak GPT-2 **masked self-attention** kullanır.
- Standart self-attention'da bir pozisyon, kendisinin **sağındaki** (gelecekteki) token'lara da bakabilir. Masked self-attention bunu önler: bir token gelecekteki pozisyonları kullanmaz.
- Attention mask **üçgen** (triangle) şeklinde uygulanır: maskelenmesi gereken yerler (üst üçgen) $-\infty$ yapılır, **ondan sonra** softmax uygulanır. $e^{-\infty} = 0$ olduğu için gelecekteki token'lar sıfır ağırlık alır.

![Üstte: skorlara attention mask uygulanıp üst üçgen -inf yapılıyor. Altta: satır boyunca softmax; ilk satır [1, 0, 0, 0], ikinci [0.48, 0.52, 0, 0]...](../../../LLM/fig/p045_0.png)

Formül olarak causal attention:

$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^{\top}}{\sqrt{d_k}} + M\right)V,
\qquad
M_{ij} = \begin{cases} 0 & j \le i \\ -\infty & j > i \end{cases}
$$

- $M$: causal mask; $i$ query pozisyonu, $j$ key pozisyonu.

PyTorch'ta mask'i üretmenin iki eşdeğer yolu:

```python
import torch

T = 4
scores = torch.randn(T, T)

# Yol 1: üst üçgen (diagonal=1 -> köşegenin kendisi maskelenmez) -inf
mask = torch.triu(torch.ones(T, T), diagonal=1).bool()
masked = scores.masked_fill(mask, float("-inf"))

# Yol 2: alt üçgen (nanoGPT tarzı) == 0 olan yerler -inf
tril = torch.tril(torch.ones(T, T))
masked2 = scores.masked_fill(tril == 0, float("-inf"))

weights = torch.softmax(masked, dim=-1)
print(torch.allclose(masked, masked2), weights[0])  # True, tensor([1., 0., 0., 0.])
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 5.6 Deep Dive into GPT-2 Attention (adım adım)

Örnek: "a robot must obey the orders given **it**" dizisinde 9. token ("it") için hesap.

1. **Create q, k, v:** Önce embedding oluşturulur (positional embedding ile), sonra attention'a verilir. Her decoder bloğunun kendi ağırlık matrisi vardır (`attn/c_attn/w`, 768 × 768·3). Token vektörü bu matrisle çarpılır; çıkan 2304 boyutlu vektör **concatenate** edilmiş q, k, v'dir ve üçe bölünür (split).

![Token vektörü (768) × c_attn ağırlığı (768 × 2304) = q9, k9, v9 yan yana; sonra split](../../../LLM/fig/p045_1.png)

2. **Split attention heads:** Multi-head self-attention. GPT-2 small'da **12 attention head** vardır; 768'lik her vektör 12 × 64'e bölünür.

![q9, k9, v9 (768) her biri 12 × 64'e bölünüyor](../../../LLM/fig/p045_2.png)

3. **Score:** Attention head #1 için token #9'a odaklanıyoruz: elimizde $q_{9,1}$ var; bunu önceki tüm $k_{1,1} \dots k_{9,1}$ ile çarpıp softmax alıyoruz (görselde "robot" %30, "must" %50, "it" %18 gibi).
4. **Sum:** Bu skorlarla value vektörlerini ağırlıklı topluyoruz → $z_{9,1}$ (64 boyut).

![Sol: q9,1 ile k1,1...k9,1 skorlanıyor. Sağ: ağırlıklı toplam z9,1 (64 boyut)](../../../LLM/fig/p046_0.png)

5. **Merge attention heads and project:** 12 kafanın $z$'leri yan yana birleştirilir (768) ve `attn/c_proj/w` (768 × 768) ile çarpılır. Bu **project** aşaması, birleştirilmiş self-attention çıktılarını FFN'in düzgün işleyebileceği bir vektöre çevirir; sonra sonuç FFN layer'a gönderilir.

![z9,1-12 birleştiriliyor (768) ve c_proj (768 × 768) ile project ediliyor; sonuç FFNN'e gidiyor](../../../LLM/fig/p046_1.png)

6. **FFN:** Blok, self-attention ile ilgili bağlamı temsiline kattıktan sonra input token'ını işler (*the block processes its input token after incorporating relevant context through self-attention in its representation*).
   - 2 katman var: **`c_fc`** ve **`c_proj`**.
   - İlk katman model boyutunun **4 katı**dır: GPT-2 small'da 768 × 4 = **3072** unit (aktivasyon GELU).
   - İkinci katman, ilk katmanın çıktısını tekrar model boyutuna (**768**) project eder.

Bu 6 adımın tamamı nanoGPT'de birkaç satırdır (`c_attn` → split → view/transpose ile head'lere böl → causal attention → head'leri birleştir → `c_proj`; ardından MLP):

```python
class CausalSelfAttention(nn.Module):

    def __init__(self, config):
        super().__init__()
        assert config.n_embd % config.n_head == 0
        # key, query, value projections for all heads, but in a batch
        self.c_attn = nn.Linear(config.n_embd, 3 * config.n_embd, bias=config.bias)
        # output projection
        self.c_proj = nn.Linear(config.n_embd, config.n_embd, bias=config.bias)
        # regularization
        self.attn_dropout = nn.Dropout(config.dropout)
        self.resid_dropout = nn.Dropout(config.dropout)
        self.n_head = config.n_head
        self.n_embd = config.n_embd
        self.dropout = config.dropout
        # flash attention make GPU go brrrrr but support is only in PyTorch >= 2.0
        self.flash = hasattr(torch.nn.functional, 'scaled_dot_product_attention')
        if not self.flash:
            print("WARNING: using slow attention. Flash Attention requires PyTorch >= 2.0")
            # causal mask to ensure that attention is only applied to the left in the input sequence
            self.register_buffer("bias", torch.tril(
                torch.ones(config.block_size, config.block_size))
                .view(1, 1, config.block_size, config.block_size))

    def forward(self, x):
        B, T, C = x.size() # batch size, sequence length, embedding dimensionality (n_embd)

        # calculate query, key, values for all heads in batch and move head forward
        # to be the batch dim
        q, k, v  = self.c_attn(x).split(self.n_embd, dim=2)
        k = k.view(B, T, self.n_head, C // self.n_head).transpose(1, 2) # (B, nh, T, hs)
        q = q.view(B, T, self.n_head, C // self.n_head).transpose(1, 2) # (B, nh, T, hs)
        v = v.view(B, T, self.n_head, C // self.n_head).transpose(1, 2) # (B, nh, T, hs)

        # causal self-attention; Self-attend: (B, nh, T, hs) x (B, nh, hs, T) -> (B, nh, T, T)
        if self.flash:
            # efficient attention using Flash Attention CUDA kernels
            y = torch.nn.functional.scaled_dot_product_attention(
                q, k, v, attn_mask=None,
                dropout_p=self.dropout if self.training else 0, is_causal=True)
        else:
            # manual implementation of attention
            att = (q @ k.transpose(-2, -1)) * (1.0 / math.sqrt(k.size(-1)))
            att = att.masked_fill(self.bias[:,:,:T,:T] == 0, float('-inf'))
            att = F.softmax(att, dim=-1)
            att = self.attn_dropout(att)
            y = att @ v # (B, nh, T, T) x (B, nh, T, hs) -> (B, nh, T, hs)
        y = y.transpose(1, 2).contiguous().view(B, T, C) # re-assemble all head outputs side by side

        # output projection
        y = self.resid_dropout(self.c_proj(y))
        return y

class MLP(nn.Module):

    def __init__(self, config):
        super().__init__()
        self.c_fc    = nn.Linear(config.n_embd, 4 * config.n_embd, bias=config.bias)
        self.gelu    = nn.GELU()
        self.c_proj  = nn.Linear(4 * config.n_embd, config.n_embd, bias=config.bias)
        self.dropout = nn.Dropout(config.dropout)

    def forward(self, x):
        x = self.c_fc(x)
        x = self.gelu(x)
        x = self.c_proj(x)
        x = self.dropout(x)
        return x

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

> Kaynak: [karpathy/nanoGPT — model.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L29-L106) — `model.py`, satır 29–106 (uyarlanmıştır: 100 karakter sınırı için uzun satırlar bölündü, kod mantığı aynı)

- Dikkat: `Block.forward`'da LayerNorm alt katmandan **önce** uygulanıyor (`x + attn(ln_1(x))`): GPT-2 **pre-norm** kullanır; BERT ise post-norm'dur (Ünite 3.6). Modern LLM'lerde pre-norm standarttır (Ünite 9).

### 5.7 Bazı önemli generation parametreleri

| Parametre | Ne yapar |
|---|---|
| `temperature` | Logit'leri $T$'ye bölerek dağılımı keskinleştirir ($T<1$) veya düzleştirir ($T>1$). $T = 1$ normal sampling. $T \to 0$ en yüksek skorlu token'ı seçmeye (greedy) yaklaşır: emin ve az rastgele. Yüksekse daha çok "uydurur". |
| `top_k` | Sampling'de sadece en olası $k$ token düşünülür. |
| `top_p` | Token'lar en olasıdan en az olasıya doğru, olasılıklar toplamı `top_p`'yi geçene kadar eklenir; sadece bu küme içinden sample edilir. |
| `num_beams` | Beam search'te paralel takip edilecek **dizi (beam)** sayısı. 1 = beam search yok. |
| `do_sample` | `True` ise sampling kullanılır; `False` ise greedy decoding (veya `num_beams > 1` ise beam search). |

- Varsayılanlar kütüphaneye göre değişir. Hugging Face `GenerationConfig`'te, modelin `generation_config.json`'unda yoksa: `temperature=1.0`, `top_k=50`, `top_p=1.0`, `do_sample=False`, `num_beams=1`. Yani `top_k` ve `top_p` ancak `do_sample=True` iken etkili olur.

**Temperature formülü:**

$$
p_i = \frac{\exp(z_i / T)}{\sum_{j} \exp(z_j / T)}
$$

- $z_i$: $i$. token'ın logit'i; $T$: temperature.
- $T < 1$: olasılıklar **keskinleşir** (büyük olan daha büyük olur).
- $T > 1$: dağılım düzleşir; daha az olası şeylere de yer kalır ve model daha "yaratıcı" olur.

**Greedy vs Beam Search (GPT açısından fark):**

- **Greedy:** Her adımda o anki en olası token'ı seçer. Kısa vadede iyi görünen ama toplamda daha düşük olasılıklı bir yola girebilir.
- **Beam search:** Her adımda en iyi `num_beams` kısmi diziyi tutar; sonunda **toplam** olasılığı en yüksek olanı seçer.

![Greedy (sol): The → nice (0.5) → woman (0.4), toplam 0.5 × 0.4 = 0.20. Beam search, 2 beam (sağ): The → dog (0.4) → has (0.9), toplam 0.4 × 0.9 = 0.36](../../../LLM/fig/p047_0.png)

- Görseldeki örnekte greedy ilk adımda "nice"ı (0.5) seçtiği için 0.20'lik diziye kilitlenir; beam search "dog" dalını da tuttuğu için 0.36'lık "The dog has" dizisini bulur.

**Top-k sampling:** En olası $K$ kelime filtrelenir ve olasılık kütlesi bu $K$ kelime arasında **yeniden dağıtılır** (renormalize).

![K = 6 olunca: "The" sonrasında top-6 kelimenin toplam olasılığı 0.68 (düz dağılım, makul adaylar dışarıda kalıyor); "The car" sonrasında 0.99 (sivri dağılım, saçma adaylar da içeride)](../../../LLM/fig/p048_0.png)

- Problem: sabit $K$ dağılımın şekline uyum sağlamaz. Düz dağılımda iyi adayları keser, sivri dağılımda kötü adayları içeri alır.

**Top-p (nucleus) sampling:** $k$ kelime yerine, kümülatif olasılığı $p$'yi aşan **en küçük olası** kelime kümesini seçer; $p$'yi aşan noktadan sonrakileri atar. Aday küme boyutu dinamiktir (Holtzman et al., 2020):

$$
V^{(p)} = \text{en küçük } V' \subseteq V \text{ öyle ki } \sum_{w \in V'} P(w \mid x_{<t}) \ge p
$$

nanoGPT'nin `generate` fonksiyonu temperature + top-k sampling'i ve auto-regressive döngüyü (tahmini prompta ekleyip tekrar besleme) birlikte gösterir:

```python
    def generate(self, idx, max_new_tokens, temperature=1.0, top_k=None):
        """
        Take a conditioning sequence of indices idx (LongTensor of shape (b,t)) and complete
        the sequence max_new_tokens times, feeding the predictions back into the model each time.
        Most likely you'll want to make sure to be in model.eval() mode of operation for this.
        """
        for _ in range(max_new_tokens):
            # if the sequence context is growing too long we must crop it at block_size
            idx_cond = (idx if idx.size(1) <= self.config.block_size
                        else idx[:, -self.config.block_size:])
            # forward the model to get the logits for the index in the sequence
            logits, _ = self(idx_cond)
            # pluck the logits at the final step and scale by desired temperature
            logits = logits[:, -1, :] / temperature
            # optionally crop the logits to only the top k options
            if top_k is not None:
                v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < v[:, [-1]]] = -float('Inf')
            # apply softmax to convert logits to (normalized) probabilities
            probs = F.softmax(logits, dim=-1)
            # sample from the distribution
            idx_next = torch.multinomial(probs, num_samples=1)
            # append sampled index to the running sequence and continue
            idx = torch.cat((idx, idx_next), dim=1)

        return idx
```

> Kaynak: [karpathy/nanoGPT — model.py, `GPT.generate`](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L306-L330) — `model.py`, satır 306–330 (uyarlanmıştır: 100 karakter sınırı için bir satır bölündü)

Hugging Face ile aynı parametreler `generate()`'e verilir (ayrıntılı kod Ünite 6'da):

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

tok = AutoTokenizer.from_pretrained("gpt2")
model = AutoModelForCausalLM.from_pretrained("gpt2")
input_ids = tok("The transformer decoder", return_tensors="pt").input_ids

greedy = model.generate(input_ids, max_new_tokens=20, do_sample=False)
beam = model.generate(input_ids, max_new_tokens=20, num_beams=4)
nucleus = model.generate(input_ids, max_new_tokens=20, do_sample=True,
                         temperature=0.8, top_k=50, top_p=0.9)
print(tok.decode(nucleus[0], skip_special_tokens=True))
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 5.8 Pre-training of GPT (GPT-2)

- GPT-2, Reddit'te paylaşılan linklerden toplanan yaklaşık **40 GB**'lık **WebText** verisiyle pre-train edilmiştir (Radford et al., 2019).
- Fikir: tek bir language model'in, ayrı ayrı denetimli eğitim almadan **birçok görev tipini** (translation, summarization, question answering...) aynı anda öğrenebilmesi; görev, prompt içinde doğal dille tarif edilir (*Language Models are Unsupervised Multitask Learners*). Bu GPT'yi son derece popüler yapmıştır.

### 5.9 Bias in GPT

- GPT modelleri internet verisinden öğrendiği için verideki toplumsal önyargıları (cinsiyet, ırk, din vb.) da öğrenir ve üretebilir. GPT-3 paper'ı bu önyargıları ayrı bir bölümde analiz eder (Brown et al., 2020, Section 6.2). Bu, Ünite 11'deki alignment çalışmalarının motivasyonlarından biridir.

### 5.10 X-shot Learning with GPT

| Tür | Prompt'ta kaç örnek? |
|---|---|
| Zero-shot | Hiç örnek vermiyoruz, sadece görev tarifi |
| One-shot | Bir örnek veriyoruz |
| Few-shot | Birkaç örnek veriyoruz |

- Burada modelin ağırlıkları **güncellenmez**; örnekler sadece prompt'a eklenir (**in-context learning**). Prompt engineering (Ünite 8) bunun üzerine kuruludur.

GPT-3 paper'ının Figure 2.1'i tabloyu İngilizce → Fransızca çeviri örneğiyle somutlaştırır: solda zero-, one- ve few-shot prompt'larında görev tarifi + (varsa) örnekler + prompt aynı bağlamda veriliyor ve hiçbir **gradient update** yapılmıyor; sağda karşılaştırma için klasik fine-tuning, her örnekten sonra ağırlıkları güncelliyor (GPT-3 için kullanılmadı).

![Zero-shot, one-shot ve few-shot in-context learning (gradient update yok) ile geleneksel fine-tuning'in (her örnekte gradient update) karşılaştırması; görev: İngilizce → Fransızca çeviri.](../../../LLM/fig/paper_brown2020_fig2_1.png)

> Figür: Brown et al. (2020), *Language Models are Few-Shot Learners*, Figure 2.1 — [arXiv:2005.14165](https://arxiv.org/abs/2005.14165)

### 5.11 GPT-3

- Analitik yetenekleri (translation, advanced research, soru cevaplama) geliştirmek için yapılmıştır.
- **175 milyar** parametre. Veri: ham hâli ~45 TB olan Common Crawl, filtrelemeden sonra ~570 GB'a iner; diğer kaynaklarla birlikte ~300 milyar token üzerinde eğitilmiştir.
- GPT-2 1.5 milyar parametre kullanır; GPT-3 öncülünden **100 kattan fazla** büyüktür (175 / 1.5 ≈ 117).

### 5.12 InstructGPT ve GPT-3.5

![GPT-3 ailesi (Mart 2023): base (2020), embeddings, instruct, code (Codex), insert/edit ve GPT-3.5 (text-davinci-003 PPO, ChatGPT / gpt-3.5-turbo PPO) modelleri](../../../LLM/fig/p049_0.png)

- **InstructGPT**, unsupervised ve supervised yöntemlerin kombinasyonudur:
  1. Önce büyük bir corpus üzerinde **unsupervised** pre-training (GPT-3).
  2. Sonra instruction'lar ve yapılandırılmış insan yazımı örneklerle (labeled data) **supervised fine-tuning (SFT)**.
  3. Ardından insanların cevapları sıraladığı verilerle bir **reward model** eğitilir ve model **PPO** ile pekiştirmeli öğrenmeyle optimize edilir. Yani InstructGPT de **RLHF** kullanır (Ouyang et al., 2022).
- **GPT-3.5** (ör. text-davinci-003, ChatGPT) de insanların talimatlarına daha iyi **align** olsun diye **Reinforcement Learning from Human Feedback (RLHF)** ile eğitilmiştir.

### Sık yapılan hatalar / sınav tuzakları

- `torch.triu(..., diagonal=0)`: token'ın **kendisini** de maskeler. Causal mask için `diagonal=1` (üst üçgen) ya da `tril == 0` kullanılır.
- Mask'i softmax'tan **sonra** uygulamak: önce $-\infty$, sonra softmax. Sonra uygularsan satırlar 1'e toplanmaz.
- `num_beams`'i "kaç token düşünülecek" sanmak: takip edilen **dizi** sayısıdır; top-k ile karıştırma.
- `temperature=0` ile HF'de sampling: `do_sample=True` iken temperature pozitif olmalı; deterministik çıktı için `do_sample=False` (greedy) kullan.
- `top_k`/`top_p`'yi `do_sample=False` iken vermek: greedy'de etkisizdir.
- GPT-2'de WPE'nin sabit (sinüzoidal) olduğunu sanmak: GPT-2'de position embedding'ler öğrenilir.
- GPT-2'nin encoder-decoder attention kullandığını sanmak: encoder yok, sadece masked self-attention + FFN.

### Endüstride

- Decoder-only mimari bugün neredeyse tüm LLM'lerin (GPT, LLaMA, Mistral, Qwen) temelidir; `AutoModelForCausalLM` ile yüklenir.
- Kendi küçük GPT'ni anlamak/eğitmek için `karpathy/nanoGPT` referans kod tabanıdır.
- Attention pratikte elle değil `F.scaled_dot_product_attention(..., is_causal=True)` ile çağrılır; FlashAttention kernel'leri otomatik seçilir.
- Üretimde generation parametreleri görev tipine göre ayarlanır: kod/çıkarım için düşük temperature veya greedy; yaratıcı yazım için temperature 0.7–1.0 + top-p 0.9.

### Pratik

#### Araya Pratik 4: GPT ve Decoder-Only Mimari

**04-A — Kısa Hatırlatma**

- GPT autoregressive next-token prediction yapar.
- Causal/masked self-attention gelecekteki token'ları kapatır.
- GPT output üretirken her adımda geçmiş token'ları prompta ekleyerek ilerler.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | Prompt BPE ile tokenlaşır | [U04-P1: ______] |
| 2 | Token + position embedding | [U04-P2: ______] |
| 3 | Causal mask uygulanır | [U04-P3: ______] |
| 4 | Decoder blokları logits üretir | [U04-P4: ______] |
| 5 | Decoding ile next token seçilir | [U04-P5: ______] |

Cevap Anahtarı: P1=BPE tokens; P2=embedding; P3=causal mask; P4=decoder logits; P5=next token

**04-B — Kritik Kodlar (Boşluklu)**

```python
from transformers import [U04-01: ______], [U04-02: ______]

tok = [U04-01: ______].from_pretrained('gpt2')
model = [U04-02: ______].from_pretrained('gpt2')
prompt = 'The transformer decoder'
input_ids = tok(prompt, return_tensors='pt').input_ids

seq_len = input_ids.shape[1]
mask = torch.triu(torch.ones(seq_len, seq_len), diagonal=[U04-03: ______]).bool()
scores = scores.masked_fill(mask, float('[U04-04: ______]'))

generated = model.generate(
    input_ids,
    max_new_tokens=[U04-05: ______],
    do_sample=[U04-06: ______]
)
```

Cevap Anahtarı: U04-01=AutoTokenizer; U04-02=AutoModelForCausalLM; U04-03=1; U04-04=-inf; U04-05=20 gibi; U04-06=False

**04-C — Output / Davranış Tahmini**

```python
tokens = ['The', 'cat']
for next_token in ['sat', '.']:
    tokens.append(next_token)
print(' '.join(tokens))
```

Cevap Anahtarı: `The cat sat .`

**Kod Hatası ve Nedeni**

```python
mask = torch.triu(torch.ones(seq_len, seq_len), diagonal=0).bool()
```

Cevap Anahtarı: `diagonal=0` token'ın kendisini de maskeler; causal mask için `diagonal=1` kullanılmalı.

**04-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | GPT ve Decoder-Only Mimari konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | GPT autoregressive next-token prediction yapar. | | |
| 3 | GPT ve Decoder-Only Mimari için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | GPT ve Decoder-Only Mimari sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. GPT ve Decoder-Only Mimari ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**04-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | GPT autoregressive next-token prediction yapar ________. |
| 2 | Causal/masked self-attention gelecekteki token'ları kapatır ________. |
| 3 | GPT output üretirken her adımda geçmiş token'ları prompta ekleyerek ilerler ________. |
| 4 | GPT ve Decoder-Only Mimari pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) kritik ifade; 2) kritik ifade; 3) kritik ifade; 4) causal mask

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Radford, A., Narasimhan, K., Salimans, T., & Sutskever, I. (2018). *Improving Language Understanding by Generative Pre-Training.* OpenAI. [PDF](https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf)
- Radford, A., Wu, J., Child, R., Luan, D., Amodei, D., & Sutskever, I. (2019). *Language Models are Unsupervised Multitask Learners.* OpenAI. [PDF](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)
- Brown, T., et al. (2020). *Language Models are Few-Shot Learners.* NeurIPS. [arXiv:2005.14165](https://arxiv.org/abs/2005.14165)
- Ouyang, L., et al. (2022). *Training language models to follow instructions with human feedback.* NeurIPS. [arXiv:2203.02155](https://arxiv.org/abs/2203.02155)
- Holtzman, A., Buys, J., Du, L., Forbes, M., & Choi, Y. (2020). *The Curious Case of Neural Text Degeneration.* ICLR. [arXiv:1904.09751](https://arxiv.org/abs/1904.09751)
- Fan, A., Lewis, M., & Dauphin, Y. (2018). *Hierarchical Neural Story Generation* (top-k sampling). ACL. [arXiv:1805.04833](https://arxiv.org/abs/1805.04833)
- Sennrich, R., Haddow, B., & Birch, A. (2016). *Neural Machine Translation of Rare Words with Subword Units* (BPE). ACL. [arXiv:1508.07909](https://arxiv.org/abs/1508.07909)
- Vaswani, A., et al. (2017). *Attention Is All You Need.* [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- Alammar, J. (2019). *The Illustrated GPT-2.* [jalammar.github.io/illustrated-gpt2](https://jalammar.github.io/illustrated-gpt2/)
- von Platen, P. (2020). *How to generate text: using different decoding methods for language generation with Transformers.* [huggingface.co/blog/how-to-generate](https://huggingface.co/blog/how-to-generate)
- Kod: [karpathy/nanoGPT](https://github.com/karpathy/nanoGPT)
