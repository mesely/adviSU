---
course: DL
course_title: "Deep Learning"
title: "Lecture 9 — Large Language Models (Transformers, Pretraining, PEFT, Prompting)"
language: tr
source: DL/09_large_language_models.md
covers:
  - "Language model tanımının hatırlatması, self-attention ve multi-head attention'ın adım adım türetmesi"
  - "Transformer'ın üç kullanım modu: encoder-only (BERT ve türevleri), encoder-decoder (T5), decoder-only (GPT)"
  - "Generation için sampling stratejileri (greedy, random, top-k, top-p, temperature), teacher forcing, KV cache"
  - "Evaluation (GLUE → MMLU, HumanEval, GSM8K, SWE-bench) ve scaling"
  - "Parameter-efficient fine-tuning (PEFT): BitFit, adapters, prefix tuning, LoRA"
  - "Prompting (zero/few-shot, chain-of-thought, in-context learning), prompt injection, veri/etik sorunları, multimodal (vision-language) modeller"
sections:
  - {line: 48, title: "9.1 Recap: language model"}
  - {line: 72, title: "9.2 Recap: transformer ve self-attention"}
  - {line: 214, title: "9.3 Pretraining'in gücü"}
  - {line: 221, title: "9.4 Transformer'ın üç kullanım modu"}
  - {line: 234, title: "9.5 Mod 1: Encoder-only — BERT ve türevleri"}
  - {line: 310, title: "9.6 Mod 2: Encoder-decoder — T5"}
  - {line: 326, title: "9.7 Mod 3: Decoder-only — GPT"}
  - {line: 372, title: "9.8 LLM generation için sampling"}
  - {line: 506, title: "9.9 Training notu: teacher forcing"}
  - {line: 516, title: "9.10 LLM'leri değerlendirmek"}
  - {line: 534, title: "9.11 Scaling"}
  - {line: 557, title: "9.12 KV cache"}
  - {line: 577, title: "9.13 PEFT (Parameter-efficient fine-tuning)"}
  - {line: 681, title: "9.14 Prompting"}
  - {line: 750, title: "9.15 Prompt injection"}
  - {line: 769, title: "9.16 Veri, kalite ve riskler"}
  - {line: 803, title: "9.17 Multimodal modeller"}
  - {line: 919, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 936, title: "Endüstride"}
  - {line: 952, title: "Kaynaklar"}
---

## Lecture 9 — Large Language Models (Transformers, Pretraining, PEFT, Prompting)

**Bu bölümde:**

- Language model tanımının hatırlatması, self-attention ve multi-head attention'ın adım adım türetmesi
- Transformer'ın üç kullanım modu: encoder-only (BERT ve türevleri), encoder-decoder (T5), decoder-only (GPT)
- Generation için sampling stratejileri (greedy, random, top-k, top-p, temperature), teacher forcing, KV cache
- Evaluation (GLUE → MMLU, HumanEval, GSM8K, SWE-bench) ve scaling
- Parameter-efficient fine-tuning (PEFT): BitFit, adapters, prefix tuning, LoRA
- Prompting (zero/few-shot, chain-of-thought, in-context learning), prompt injection, veri/etik sorunları, multimodal (vision-language) modeller

### 9.1 Recap: language model

- **Vocabulary**: $V = \{w_1, \dots, w_{|V|}\}$.
- Bir **language model**, bir kelime dizisine (n consecutive word'den oluşan parçaya) olasılık atar.
  Chain rule ile:

$$
P(w_1, w_2, \dots, w_n) = \prod_{t=1}^{n} P(w_t \mid w_1, w_2, \dots, w_{t-1})
$$

- Sezgi: "skibidi banana trosky reactor" → **düşük** olasılık; "I am so glad to have enrolled in this course" → **yüksek** olasılık.
- **Conditional language model**: ek bir bağlam $C$ (prompt, task bilgisi) verildiğinde dizinin olasılığı:

$$
P(w_1, \dots, w_n \mid C) = \prod_{t=1}^{n} P(w_t \mid w_1, \dots, w_{t-1}, C)
$$

- $C$ şunlar olabilir:
  - Bir source cümle (translation için)
  - Bir soru ya da prompt (question answering için)
  - Bir task identifier (summarization için)
  - Örnek: "Translate 'The cat sat on the mat' into French"
- Bunu şöyle düşün: LM bir "otomatik tamamlama" makinesi. Conditional LM ise "şu talimata göre otomatik tamamla" makinesi.

### 9.2 Recap: transformer ve self-attention

- Model günümüzde genelde bir **transformer** ile implement edilir: temelde **multi-head self-attention block**'ları
  ve **MLP**'lerden oluşan bir yığın (stack) (Vaswani et al., 2017).

#### Self-attention adım adım

Input: $n$ token'ın embedding'leri, satır satır bir matriste: $X \in \mathbb{R}^{n \times d}$.

1. **Query, key, value** hesapla (üç öğrenilen projection):

$$
Q = X W^Q, \quad K = X W^K, \quad V = X W^V, \qquad W^Q, W^K \in \mathbb{R}^{d \times d_k},\ W^V \in \mathbb{R}^{d \times d_v}
$$

2. Key'lerle query'lerin **matrix multiplication**'ı: $S = Q K^\top \in \mathbb{R}^{n \times n}$.
   $S_{ij} = q_i \cdot k_j$, yani token $i$'nin token $j$'ye ne kadar "ilgi" duyduğu.
3. $\sqrt{d_k}$ ile ölçekle, satır bazında **softmax** al. Çıkan matris **(self-)attention matrix**:

$$
A = \text{softmax}\left(\frac{Q K^\top}{\sqrt{d_k}}\right), \qquad \sum_j A_{ij} = 1
$$

4. Output hidden state'ler: attention matrix ile value'ların çarpımı:

$$
\text{Attention}(Q, K, V) = A V = \text{softmax}\left(\frac{Q K^\top}{\sqrt{d_k}}\right) V
$$

- Semboller: $n$ = sequence length, $d$ = model boyutu, $d_k$ = key/query boyutu, $d_v$ = value boyutu.
- **Neden $\sqrt{d_k}$?** $q$ ve $k$'nin bileşenleri ortalaması 0, varyansı 1 olan bağımsız değişkenler ise
  $q \cdot k = \sum_{m=1}^{d_k} q_m k_m$'in varyansı $d_k$ olur. Büyük skorlar softmax'ı doyurur (neredeyse one-hot),
  gradient'ler küçülür. $\sqrt{d_k}$'ye bölmek varyansı 1'e çeker.
- Output'un $i$. satırı $o_i = \sum_j A_{ij} v_j$: value'ların **ağırlıklı ortalaması**. Bunu şöyle düşün:
  her token bir "soru" ($q$) soruyor, diğer token'lar "etiket" ($k$) gösteriyor; etiket soruya ne kadar uyuyorsa
  o token'ın "içeriği" ($v$) o kadar çok karışıma giriyor.
- **Causal (masked) self-attention**: decoder'da token $i$, $j > i$ olan token'ları görmemeli. Softmax'tan önce
  $S_{ij} = -\infty$ ($j > i$) yapılır; $e^{-\infty} = 0$ olduğu için gelecek token'lar ağırlık alamaz.

![Self-attention: query-key çarpımı, softmax ile attention matrix, value'larla çarpım](../../../DL/fig/l09_p009_1.png)

#### Multi-head attention

- Birden fazla attention'ı **paralel** kullanmak, input sequence'teki kelimeler arasındaki **farklı etkileşimleri**
  yakalamaya yardım eder (biri syntax'a, biri coreference'a bakabilir).
- Her head'in hidden state boyutu, toplam boyutun **head sayısına bölümüdür** ($d_k = d / h$); head'lerin çıktıları
  **concatenate** edilir ve bir **linear layer** ile birleştirilip final hidden state'ler elde edilir:

$$
\text{head}_i = \text{Attention}(X W_i^Q, X W_i^K, X W_i^V), \qquad
\text{MultiHead}(X) = \text{Concat}(\text{head}_1, \dots, \text{head}_h)\, W^O
$$

![Multi-head attention: her head ayrı Q/K/V, çıktılar concat + linear](../../../DL/fig/l09_p010_1.png)

nanoGPT'de causal multi-head self-attention'ın tamamı (tüm head'ler tek batch'te hesaplanıyor):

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
            self.register_buffer("bias", torch.tril(torch.ones(config.block_size, config.block_size))
                                        .view(1, 1, config.block_size, config.block_size))

    def forward(self, x):
        B, T, C = x.size() # batch size, sequence length, embedding dimensionality (n_embd)

        # calculate query, key, values for all heads in batch and move head forward to be the batch dim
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
```

> Kaynak: [karpathy/nanoGPT — model.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L29-L76) — karpathy/nanoGPT, `model.py` (uyarlanmıştır: `scaled_dot_product_attention` çağrısı satır uzunluğu için üç satıra bölündü; birkaç orijinal satır 100 karakteri aşıyor)

- `else` dalı yukarıdaki formülün birebir karşılığı: `q @ k^T`, `/ sqrt(d_k)`, `masked_fill(-inf)` (causal mask), softmax, `@ v`.
- Bir transformer block = attention + MLP, her ikisi de **residual** ve **pre-LayerNorm** ile:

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

> Kaynak: [karpathy/nanoGPT — model.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L94-L106) — karpathy/nanoGPT, `model.py`

- PyTorch'un hazır modülü: `nn.MultiheadAttention`. Dokümandaki kullanım örneği:

```python
>>> multihead_attn = nn.MultiheadAttention(embed_dim, num_heads)
>>> attn_output, attn_output_weights = multihead_attn(query, key, value)
```

> Kaynak: [PyTorch — torch.nn.MultiheadAttention](https://github.com/pytorch/pytorch/blob/5d419bd8ef3d7bcfc1016a30359137a8089f54f7/torch/nn/modules/activation.py#L1154-L1155) — pytorch/pytorch, `torch/nn/modules/activation.py` (docstring; yayımlanmış hâli: [docs.pytorch.org](https://docs.pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html))

### 9.3 Pretraining'in gücü

- **Scaling unsupervised learning on the internet**: transformer'lar, üstün **scaling** kapasiteleri sayesinde
  mevcut devasa **unlabeled** veriyi kullanabilir.
- Neden? RNN sequential (adım adım) çalışır; transformer'da tüm token'lar paralel işlenir → GPU'ya çok daha uygun,
  çok daha fazla veriyle eğitilebilir.

### 9.4 Transformer'ın üç kullanım modu

| Mod | Context | Nasıl pretrain edilir? | Örnek |
|---|---|---|---|
| **Encoder-only** | Bidirectional: geleceği de görür | Masked LM (kelime tahmini) | BERT, RoBERTa, ELECTRA, ViT |
| **Encoder-decoder** | Encoder bidirectional, decoder causal | Span corruption (denoising) | T5, BART |
| **Decoder-only** | Causal: sadece geçmiş | Language modeling (next token) | GPT ailesi, LLaMA |

- Encoder-only: "Güçlü representation'lar kurmak için nasıl eğitiriz?"
- Encoder-decoder: "Encoder'ın ve decoder'ın iyi tarafları? En iyi pretraining nasıl?"
- Decoder-only: şimdiye kadar gördüğümüz language model'ler. Generation için güzel; gelecek kelimelere
  koşullanamaz. **En büyük pretrained modellerin hepsi decoder'dır.**

### 9.5 Mod 1: Encoder-only — BERT ve türevleri

- Sadece transformer encoder kullanıldığında, input token dizisi **aynı sayıda context-aware representation**'a
  dönüşür; bunlar sonra output'a project edilebilir.
- Encoder **bidirectional** context alır (tüm diziyi görür) → bu yüzden klasik language modeling **yapamayız**
  (cevabı zaten görüyor).
- **Vision Transformer (ViT)** da encoder-only'dir: image patch'lerinden oluşan diziyi, özel bir `<cls>` token'ının
  representation'ına çevirir. Bu representation tüm input token'larına bağlı olduğu için classification label'larına
  project edilir.
- Bu tasarım, text üzerinde pretrain edilmiş popüler encoder-only transformer'dan esinlendi: **BERT**.

#### BERT (Bidirectional Encoder Representations from Transformers)

- Devlin et al. (Google), 2018. Transformer encoder'ını kullanarak **word ve sentence embedding** üreten
  pretrained language representation modeli; sonra **downstream task**'lere (classification, question answering,
  named entity recognition) fine-tune edilir.
- Ardışık cümleler iki adımda modellenir:
  1. Cümleler arasına özel bir **[SEP]** token'ı konur.
  2. Her token'a, hangi cümleye ait olduğunu söyleyen öğrenilmiş bir **segment embedding** eklenir.
- Input = token embedding + segment embedding + position embedding.
- BERT, Google'ın **WordPiece** tokenizer'ını kullanır.

![BERT input representation: token + segment + position embedding](../../../DL/fig/l09_p014_1.png)

#### BERT'in pretext task'leri

1. **Masked language modeling (MLM)**: input cümlelerindeki token'ların rastgele **%15**'ini maskele; amaç bunları
   bidirectional context ile geri kurmak. Kelime tahmin oyunu.
   - Detay (paper): seçilen %15'in %80'i `[MASK]`, %10'u rastgele token, %10'u değişmeden kalır. Böylece
     fine-tuning'de hiç görülmeyecek `[MASK]` token'ına aşırı bağımlılık azalır.
2. **Next sentence prediction (NSP)**: iki cümle (A ve B) verildiğinde B, A'nın devamı mı? Cümleler arası ilişkiyi
   öğrenmeye yardım edebilir.
   - Training verisinin %50'si gerçek ardışık cümle çifti, %50'si corpus'tan rastgele cümle çifti. **Binary classifier.**

#### BERT detayları

| Model | Layer | Hidden dim | Attention head | Parametre |
|---|---|---|---|---|
| BERT-base | 12 | 768 | 12 | 110M |
| BERT-large | 24 | 1024 | 16 | 340M |

- Training verisi: **BooksCorpus** (800M kelime) + **English Wikipedia** (2.500M kelime).
- Pretraining pahalı, tek GPU'da pratik değil: BERT 64 TPU chip ile toplam 4 gün eğitildi (TPU = tensor
  işlemlerini hızlandıran özel donanım). (Paper'a göre bu süre BERT-large için.)
- Fine-tuning tek GPU'da pratik ve yaygın: **"Pretrain once, finetune many times."**
- BERT çok popüler ve çok yönlüydü; fine-tune edilmiş BERT birçok task'te yeni SOTA getirdi (GLUE task'leri):
  - **QQP**: Quora Question Pairs (paraphrase soru tespiti)
  - **QNLI**: question answering verisi üzerinde natural language inference
  - **SST-2**: sentiment analysis
  - **CoLA**: corpus of linguistic acceptability (cümle gramatik mi?)
  - **STS-B**: semantic textual similarity
  - **MRPC**: Microsoft paraphrase corpus
  - **RTE**: küçük bir natural language inference corpus'u

#### BERT extension'ları

- **RoBERTa** (Liu et al., 2019): temelde BERT'i **daha uzun** eğit ve **NSP'yi kaldır**. Daha fazla compute ve
  daha fazla veri, encoder'ı değiştirmeden bile pretraining'i iyileştirebilir.
- **SpanBERT** (Joshi et al., 2020): ardışık kelime **span**'lerini maskelemek daha zor ve daha faydalı bir
  pretraining task'i.
- Neden her şey için BERT kullanmıyoruz? Çünkü **sadece encoder**. Input'ları için mükemmel representation'lar
  üretir, onları adapte edersin; ama **autoregressive** (her seferinde 1 kelime) generation için uygun değil.
  Onun için decoder lazım.
- **ELECTRA** (Clark et al., 2020): generative değil **discriminative** bir self-supervised objective ile pretrain
  edilir: **replaced token detection**.
  - Bir **generator** (küçük MLM), input'taki bazı token'ları makul ama yanlış token'larla değiştirip bozuk versiyon
    üretir; MLM objective'i ile eğitilir.
  - Daha büyük bir **discriminator**, token seviyesinde "bu token orijinal mi, değiştirilmiş mi?" sorusunu doğru
    cevaplama olasılığını maksimize edecek şekilde eğitilir.
  - Downstream task'lere **discriminator** fine-tune edilir.
  - Daha **compute-efficient**: training sinyali sadece maskelenen %15'ten değil, **her input token'ından** gelir.
  - Aynı FLOP seviyesinde ELECTRA, RoBERTa'yı geçti.
  - Not: GAN'a benziyor ama değil; generator discriminator'ı kandırmak için değil, maximum likelihood (MLM) ile eğitilir.

![ELECTRA: generator token'ları değiştirir, discriminator her token için original/replaced der](../../../DL/fig/l09_p021_1.png)

### 9.6 Mod 2: Encoder-decoder — T5

- Raffel et al. (Google, 2019) en iyi çalışan pretraining'in **span corruption** olduğunu buldu. Modelleri: **T5**.
- Input'tan farklı uzunluktaki ardışık span'leri **unique placeholder**'larla değiştir (`<X>`, `<Y>`, ...);
  decoder çıkarılan span'leri üretsin.
  - Örnek: "Thank you `<X>` me to your party `<Y>` week." → hedef: "`<X>` for inviting `<Y>` last `<Z>`"
- Raffel et al., kendi task'leri için encoder-decoder'ın decoder-only'den, span corruption'ın (denoising) ise
  language modeling'den daha iyi çalıştığını buldu.
- T5'in ilginç özelliği: geniş bir soru yelpazesine cevap verecek şekilde fine-tune edilebilir ve bilgiyi
  **kendi parametrelerinden** çeker (closed-book QA). Benchmark'lar (hepsi "open-domain" versiyonları):
  - **NQ**: Natural Questions
  - **WQ**: WebQuestions
  - **TQA**: TriviaQA

![T5 span corruption: span'ler placeholder ile değiştirilir, decoder onları üretir](../../../DL/fig/l09_p023_3.png)

### 9.7 Mod 3: Decoder-only — GPT

- Language model'ler: şimdiye kadar gördüklerimiz. Generation için güzel; gelecek kelimelere koşullanamaz.
- En büyük pretrained modellerin hepsi decoder. Diğer adları: **causal LLM**, **autoregressive LLM**, **left-to-right LLM**.
- Decoder-only modellerde **cross-attention yoktur** (context vector sağlayacak encoder yok); temelde
  **masked (multi-head) self-attention** block'larının yığınıdır.
- Genelde **language model** olarak pretrain edilir (sonraki kelimeyi tahmin), sonra **generator** olarak fine-tune edilir.

![Decoder-only transformer: masked self-attention block'ları, cross-attention yok](../../../DL/fig/l09_p026_2.png)

#### GPT (Radford et al., OpenAI, 2018)

- Birçok pratik NLP task'i **word prediction** olarak ifade edilebilir:
  - **Sentiment analysis**: Input: "The sentiment of the sentence 'I like Jackie Chan' is" → Output: "positive".
    Birleşik dizi: "The sentiment of the sentence 'I like Jackie Chan' is positive".
  - **Question answering**: Input: "What is the capital of Honduras? A:" → Output: "Tegucigalpa".
    Masked self-attention sayesinde model cevabı üretirken sadece "What is the capital of Honduras"'a attend eder.
  - **Summarization**: metin + "tl;dr:" → özet (slayttaki figür).
- Fine-tuning örneği (QA): Input "What is the capital of France?", target "Paris", birleşik dizi
  "What is the capital of France? Paris". Model "Paris"'i tahmin ederken sadece sorunun kendisine attend eder.
- 2018 GPT'si decoder pretraining'de büyük başarıydı:
  - 12 layer'lı transformer decoder, **117M** parametre
  - 768 boyutlu hidden state, 3072 boyutlu feed-forward hidden layer
  - **BooksCorpus** üzerinde eğitildi: 7000'den fazla benzersiz kitap; uzun ardışık metin parçaları içerir →
    long-distance dependency öğrenmek için ideal.
  - "GPT" kısaltması orijinal paper'da hiç geçmez; "Generative PreTraining" ya da "Generative Pretrained Transformer"
    olabilir.
- **GPT-2** (Radford et al., OpenAI, **2019**): GPT'nin daha büyük (**1.5B**) ve daha fazla veriyle (WebText)
  eğitilmiş versiyonu; görece ikna edici doğal dil örnekleri ürettiği gösterildi.

#### Pretraining neler öğretir?

Pretrained modellerin dilin istatistiksel özellikleri hakkında çok çeşitli şeyler öğrendiğine dair kanıt artıyor:

| Cümle | Öğrenilen şey |
|---|---|
| Sabanci University is located in ___, Türkiye. | Trivia (dünya bilgisi) |
| I put ___ fork down on the table. | Syntax |
| The woman walked across the street, checking for traffic over ___ shoulder. | Coreference |
| I went to the ocean to see the fish, turtles, seals, and ___. | Lexical semantics / topic |
| ...the value I got from the two hours watching it was the sum total of the popcorn and the drink. The movie was ___. | Sentiment |
| Iroh went into the kitchen to make some tea. Standing next to Iroh, Zuko pondered his destiny. Zuko left the ___. | Biraz reasoning (daha zor) |
| 1, 1, 2, 3, 5, 8, 13, 21, ___ | Basit aritmetik (Fibonacci'yi gerçekten öğrenmezler) |

- Modeller ayrıca ırkçılık, cinsiyetçilik ve her türlü kötü **bias**'ı da öğrenir (ve büyütebilir).

### 9.8 LLM generation için sampling

- Language modeling, tüm token uzayı üzerinde bir olasılık dağılımı üretip input'a göre sonraki token'ı seçmektir.
  Şimdiye kadar en yüksek olasılıklı token'ı seçtiğimizi varsaydık; bu her zaman iyi fikir değil.
- Temel trade-off: **quality vs diversity**.
  - Yüksek olasılıklı kelimeleri öne çıkar: + quality (daha doğru, tutarlı, factual), − diversity (sıkıcı, tekrarlı).
  - Orta olasılıklı kelimeleri öne çıkar: + diversity (yaratıcı, çeşitli), − quality (daha az factual, tutarsız).

#### Greedy sampling

$$
w_t = \arg\max_{w} P(w \mid w_1, \dots, w_{t-1})
$$

- Deterministic, hızlı, tutarlı metin. Ama tekrarlı / fazla tahmin edilebilir çıktılara yol açabilir, yaratıcı
  alternatifleri kaçırır.

#### Random sampling

$$
w_t \sim P(w_t \mid w_1, \dots, w_{t-1})
$$

- Token, tahmin edilen olasılığıyla orantılı seçilir: yüksek olasılıklılar daha muhtemel, ama her token'ın şansı var.
- Diversity ve yaratıcılık artar; ama rastlantısallık yüzünden tutarsız veya alakasız metin üretebilir.
- Sorun: dağılımın **kuyruğunda** (tail) çok sayıda tuhaf, düşük olasılıklı kelime var. Her biri tek başına düşük
  olasılıklı, ama **toplamda** dağılımın büyük bir kısmını oluşturuyorlar; bu yüzden yeterince sık seçilip garip
  cümleler üretiyorlar.

#### Top-k sampling

- En olası $k$ token'ı al ($V_k$), olasılıkları bu küme üzerinde toplam 1 olacak şekilde **renormalize** et, oradan sample'la:

$$
P'(w \mid \cdot) = \frac{P(w \mid \cdot)}{\sum_{w' \in V_k} P(w' \mid \cdot)} \ \ (w \in V_k), \qquad w_t \sim P'(w_t \mid V_k)
$$

- Rastlantısallığı yüksek olasılıklı token'larla sınırlayarak coherence ve diversity'yi dengeler.
- Sorun: sabit $k$, dağılıma göre çok kısıtlayıcı (dağılım düzken) ya da çok geniş (dağılım sivriyken) olabilir.

#### Top-p (nucleus) sampling

- Kümülatif olasılığı eşik $p$'yi aşan **en küçük** token kümesinden ("nucleus") sample'la (Holtzman et al., 2019).
  Örn. $p = 0.9$: olasılık kütlesinin %90'ını oluşturan en küçük token kümesi.
- En küçük $V_p$'yi seç öyle ki

$$
\sum_{w \in V_p} P(w \mid \cdot) \ge p,
$$

  sonra olasılıkları $V_p$ üzerinde renormalize et ve $w_t \sim P'(w_t \mid V_p)$.
- Dağılıma **dinamik** uyum sağlar (top-k'dan esnek). $p$ çok yüksekse yine tutarsız çıktılar üretebilir.

#### Temperature sampling

- Logit'leri (softmax öncesi değerler) temperature $\tau$ ile ölçekle:

$$
z'_t = \frac{z_t}{\tau}, \qquad P(w_t = i \mid \cdot) = \text{softmax}(z'_t)_i = \frac{e^{z_{t,i}/\tau}}{\sum_j e^{z_{t,j}/\tau}}
$$

- $\tau > 1$: dağılım daha **uniform** (daha rastgele). $\tau < 1$: daha **sivri** (daha deterministic).
  $\tau \to 0$: greedy; $\tau = 1$: dağılım değişmez.
- Neden? $\tau$ küçüldükçe softmax'a giden skorlar büyür; softmax büyük değerleri 1'e, küçükleri 0'a iter → dağılım
  "açgözlü" (greedy) olur.
- İnce kontrol sağlar ama $\tau$'nun tune edilmesi gerekir.

**Küçük örnek:** logit'ler $z = [2, 1, 0]$.

| $\tau$ | Olasılıklar (yaklaşık) |
|---|---|
| 1 | $[0.665, 0.245, 0.090]$ |
| 0.5 | $[0.867, 0.117, 0.016]$ |
| 2 | $[0.506, 0.307, 0.186]$ |

- Top-k ($k=2$, $\tau=1$): $[0.665, 0.245] / 0.910 = [0.731, 0.269]$. Top-p ($p = 0.9$): $0.665 < 0.9$,
  $0.665 + 0.245 = 0.910 \ge 0.9$ → nucleus ilk iki token, aynı sonuç.

nanoGPT'nin `generate` fonksiyonu temperature + top-k sampling'i tam olarak böyle yapıyor:

```python
    def generate(self, idx, max_new_tokens, temperature=1.0, top_k=None):
        """
        Take a conditioning sequence of indices idx (LongTensor of shape (b,t)) and complete
        the sequence max_new_tokens times, feeding the predictions back into the model each time.
        Most likely you'll want to make sure to be in model.eval() mode of operation for this.
        """
        for _ in range(max_new_tokens):
            # if the sequence context is growing too long we must crop it at block_size
            idx_cond = idx if idx.size(1) <= self.config.block_size else idx[:, -self.config.block_size:]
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

> Kaynak: [karpathy/nanoGPT — model.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py#L306-L330) — karpathy/nanoGPT, `model.py`

- Top-k'nın renormalizasyonu ayrıca yapılmıyor: dışarıda kalanların logit'i $-\infty$ yapılınca softmax otomatik renormalize ediyor.

Hugging Face `transformers`'ta aynı stratejiler `generate()` argümanlarıyla seçilir; dokümandaki sampling örneği:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from accelerate import Accelerator

device = Accelerator().device

tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-2-7b-hf")
inputs = tokenizer("Hugging Face is an open-source company", return_tensors="pt").to(device)

model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-2-7b-hf", dtype=torch.float16).to(device)
# explicitly set to 100 because Llama2 generation length is 4096
outputs = model.generate(**inputs, max_new_tokens=50, do_sample=True, num_beams=1)
tokenizer.batch_decode(outputs, skip_special_tokens=True)
```

> Kaynak: [Hugging Face Transformers — Generation strategies](https://github.com/huggingface/transformers/blob/1d95f4f02a6d2dbfbbe5373b8af2325449259d3a/docs/source/en/generation_strategies.md?plain=1#L56-L71) — huggingface/transformers, `docs/source/en/generation_strategies.md` (uyarlanmıştır: dokümandaki örnek çıktı satırı çıkarıldı; yayımlanmış hâli: [huggingface.co/docs](https://huggingface.co/docs/transformers/generation_strategies))

- `do_sample=False` → greedy (default). Top-k/top-p/temperature için `generate(..., do_sample=True, top_k=50, top_p=0.9, temperature=0.7)`.

### 9.9 Training notu: teacher forcing

- Her pozisyon $t$'de model 1'den $t$'ye kadar **doğru** (reference) token'ları görür ve $t+1$'deki token için
  loss'u hesaplar.
- $t+1$'e geçtiğimizde modelin $t+1$ için **tahmin ettiği** token'ı yok sayarız; yerine **doğru** kelimeyi context'e
  ekleyip devam ederiz.
- Bu sayede transformer'da tüm pozisyonların loss'u **tek forward pass**'te, paralel hesaplanır (causal mask sayesinde).
- Yan etkisi: **exposure bias**. Training'de model hep doğru geçmişi görür; inference'ta kendi (muhtemelen hatalı)
  çıktılarını görür.

### 9.10 LLM'leri değerlendirmek

- 2018'de **GLUE** (General Language Understanding Evaluation) vardı: transfer learning kullanan modeller için
  9 language understanding task'i ve bir leaderboard. Hızla **süper-insan** performanslarla doydu (saturated);
  **SuperGLUE**'ya genişletildi ([gluebenchmark.com/leaderboard](https://gluebenchmark.com/leaderboard/)).
- Bugün tek bir dominant benchmark yok; SOTA birden fazla benchmark'ın birleşik skoruyla belirlenir:
  MMLU, HumanEval, GSM8K, SWE-bench, BBH, CodeXGLUE vb.

| Benchmark | Ne ölçer | Slayttaki skorlar (2025 itibarıyla) |
|---|---|---|
| **MMLU** | STEM, beşeri bilimler ve profesyonel alanlarda 57 task; multiple-choice | Claude 3.7 Sonnet %89.2; GPT-4.5 %88.7; Gemini 2.5 Pro %87.5 |
| **HumanEval** | Kodlamada fonksiyonel doğruluk | DeepSeek-R1 %92; Claude 3.7 Sonnet %90; Llama 4 %88 |
| **SWE-bench** | Uçtan uca yazılım mühendisliği task'leri (gerçek GitHub issue'ları) | Gemini 2.5 Pro %45; o1 %42 |
| **GSM8K** | Matematik reasoning, adım adım problem çözme | o1-preview %96; Claude 3.7 %94; DeepSeek-V3 %92 |

- Not: bu rakamlar slayttan; benchmark skorları hızla eskir ve değerlendirme ayarına (few-shot sayısı, CoT, versiyon)
  göre değişir.

### 9.11 Scaling

- LLM performansı üç şeye bağlıdır:
  - **Model size**: parametre sayısı
  - **Dataset size**: training verisi miktarı
  - **Compute**: harcanan hesaplama (FLOPs vb.)
- Model, parametre ekleyerek (daha fazla layer, daha geniş), daha fazla veriyle ya da daha fazla iterasyonla
  iyileştirilebilir. LLM'in loss'u bu üçünün her biriyle **power-law** olarak ölçeklenir (Kaplan et al., 2020):

$$
L(N) \approx \left(\frac{N_c}{N}\right)^{\alpha_N}, \quad L(D) \approx \left(\frac{D_c}{D}\right)^{\alpha_D}, \quad
L(C) \approx \left(\frac{C_c}{C}\right)^{\alpha_C}
$$

  - $N$: parametre, $D$: token sayısı, $C$: compute; $\alpha$'lar küçük pozitif üsler (Kaplan'da yaklaşık 0.05–0.1).
  - Log-log grafikte düz çizgi demek.
- **Parametre sayısı hesabı:** bir transformer layer'ında attention ($W^Q, W^K, W^V, W^O$: $4d^2$) + MLP
  ($d \to 4d \to d$: $8d^2$) = yaklaşık $12d^2$ parametre. $n$ layer için $\approx 12\, n\, d^2$.
  - GPT-3: $n = 96$, $d = 12288$ → $12 \times 96 \times 12288^2 \approx 1.74 \times 10^{11} \approx 175$ milyar parametre.
- Gopher (Rae et al., 2021) gibi çalışmalar modeli büyütmenin çoğu task'te kazanç sağladığını gösterdi.
- Ek bilgi: Hoffmann et al. (2022, "Chinchilla"), sabit compute bütçesinde parametre ve token sayısının birlikte
  ölçeklenmesi gerektiğini (kabaca parametre başına ~20 token) gösterdi; birçok büyük model "undertrained" idi.

### 9.12 KV cache

- **KV cache**: geçmiş attention state'lerinin (key ve value'ların) hafızası; LLM'in yeni token'ları her şeyi baştan
  hesaplamadan üretmesini sağlar.
- Her attention layer'ında model, dizideki tüm token'lar için Q, K, V hesaplar. Bir token'ın neye attend edeceğine
  karar vermek için mevcut token'ın query'si tüm geçmiş key'lerle karşılaştırılır, ilgili value'lar birleştirilir.
- **KV cache olmadan**: her yeni generation adımında tüm dizi için (ilk token'dan mevcut token'a kadar) key ve
  value'lar yeniden hesaplanır. Çok verimsiz; önceki token'lar zaten değişmiyor (causal mask sayesinde).
- **KV cache ile**: önceden işlenmiş tüm token'ların K ve V tensor'ları saklanır. Sonraki token için sadece yeni
  token'ın Q, K, V'si hesaplanır, cache'teki K/V tekrar kullanılır. Gereksiz hesaplama dramatik azalır, inference hızlanır.
- Maliyet: hesaplama azalır ama **memory** artar. Cache boyutu yaklaşık

$$
2 \times n_{\text{layers}} \times n_{\text{heads}} \times d_{\text{head}} \times T \times \text{batch} \times \text{bytes/element}
$$

  (2 = K ve V). Uzun context'te memory'nin büyük kısmını KV cache yer.

![KV cache: önceki adımların K ve V'si saklanır, sadece yeni token için hesaplanır](../../../DL/fig/l09_p043_1.png)

### 9.13 PEFT (Parameter-efficient fine-tuning)

- **PEFT**: pretrained bir modeli yeni bir task'e ya da domain'e, milyarlarca parametresinin tamamını güncellemeden
  adapte etmek. Parametrelerin sadece küçük bir alt kümesi değiştirilir ya da eklenir; orijinal weight'ler **frozen** kalır.
- Training maliyetini ve storage ihtiyacını büyük ölçüde düşürür; performansı korur (bazen artırır).
- Yaygın teknikler:
  - **Adapters**: her transformer block'unun içine küçük, eğitilebilir layer'lar koy; sadece onları eğit.
  - **BitFit**: networkün sadece **bias** terimlerini eğit; son derece hafif.
  - **LoRA**: weight güncellemesini iki **low-rank** matrisin çarpımı olarak temsil et.
  - **Prefix-tuning**: input'un başına eklenen özel, eğitilebilir embedding'ler öğren.

#### BitFit

- Attention layer'ında ve MLP feed-forward layer'ında bias terimlerinin sadece (bir kısmı) güncellenir.
- Tüm parametrelerin yalnızca ~**%0.04**'ü güncellenir (paper: bias'ların bir alt kümesi için; tüm bias'lar ~%0.08).
- Deneysel sonuç: rastgele seçilmiş küçük bir parametre kümesini tune etmek bile iyi sonuç verebiliyor.

#### Adapters

- Büyük modelin transformer layer'larının içine **adapter layer**'ları ekle. Fine-tuning'de orijinal parametreler
  sabit, sadece adapter'lar tune edilir. Her task için tam model saklamaya gerek yok; sadece adapter parametreleri
  (~%3.6) saklanır.
- Standart yaklaşım (Houlsby et al., 2019): her sublayer'dan sonra (hem multi-head attention hem feed-forward)
  **bottleneck**'li iki katmanlı bir feed-forward network. Adapter, feature boyutunu küçük bir boyuta project eder,
  sonra tekrar orijinal boyuta çıkarır:

$$
h \leftarrow h + f(h W_{\text{down}})\, W_{\text{up}}, \qquad W_{\text{down}} \in \mathbb{R}^{d \times m},\ W_{\text{up}} \in \mathbb{R}^{m \times d},\ m \ll d
$$

  - $f$: nonlinearity. Residual bağlantı sayesinde $W_{\text{up}} \approx 0$ ile başlatılırsa adapter başta identity gibi davranır.
- Sonuçlar (GLUE, BERT-Large): adapter'lar full fine-tuning'e yakın (**80.0 vs 80.4**). Optimal adapter boyutu
  dataset'e göre değişir.

![Adapter: attention ve feed-forward sonrası bottleneck'li küçük FFN](../../../DL/fig/l09_p046_1.png)

#### Prefix tuning

- Ana fikir (Li & Liang, 2021): transformer parametrelerini **dondur**, her task için bir **prefix**'i (ona karşılık
  gelen activation'ları) optimize et.
- Her task için sadece prefix representation'ları saklanır → modüler ve yer tasarruflu.
- Autoregressive LM: **bir** prefix token seti. Encoder-decoder: **iki** set (encoder ve decoder için).
- Prefix activation'ları **tüm layer'lar** için öğrenilir (sadece input embedding'e değil).
- Diğer hafif baseline'ları geçer ve parametrelerin ~%0.1'i ile fine-tuning'e yakın performans verir.

![Prefix tuning: her task için öğrenilen prefix activation'ları, model frozen](../../../DL/fig/l09_p048_1.png)

#### LoRA

- Büyük $W \in \mathbb{R}^{d \times k}$ matrislerini güncellemek yerine (Hu et al., 2021) LoRA $W$'yi dondurur ve
  **low-rank** bir güncelleme öğrenir:

$$
W' = W + \Delta W, \qquad \Delta W = A B, \qquad A \in \mathbb{R}^{d \times r},\ B \in \mathbb{R}^{r \times k},\ r \ll \min(d, k)
$$

  - Böylece sadece çok az parametre eğitilir. (Paper'ın notasyonunda $\Delta W = BA$; isimler yer değiştirmiş, fikir aynı.)
  - Forward: $h = W x + \frac{\alpha}{r} \Delta W x$; $\alpha$ bir ölçekleme sabiti. Bir faktör 0 ile başlatılır →
    training başında $\Delta W = 0$, model orijinaliyle aynı.
- **Örnek:** $W \in \mathbb{R}^{4096 \times 4096}$ → $4096^2 \approx 16.8$M parametre.
  - LoRA (rank $r$): $A \in \mathbb{R}^{4096 \times r}$, $B \in \mathbb{R}^{r \times 4096}$ → $4096r + 4096r = 8192r$ parametre.
  - $r = 8$: 65.536 ≈ 64k parametre, full güncellemenin **%0.39**'u.
  - $r = 16$: 131.072 ≈ 128k parametre, **%0.78**.
- Sonuç: daha iyi accuracy, daha az parametre, daha hafif memory ihtiyacı.
- Inference'ta $W' = W + AB$ önceden toplanıp **merge** edilebilir → ekstra latency **sıfır**.

![LoRA: frozen W'nin yanında eğitilen low-rank A ve B](../../../DL/fig/l09_p051_1.png)

#### LoRA vs diğerleri

| Yöntem | Dezavantaj | LoRA'da? |
|---|---|---|
| Adapters | Adapter layer'ları sırayla işlendiği için yüksek inference latency; ek derinlik daha fazla senkron GPU işlemi demek | Ek derinlik yok |
| Prefix tuning | Optimize etmesi zor; sequence length'in bir kısmını adaptasyona ayırmak task için kalan uzunluğu azaltır | Böyle bir sorun yok |

Hugging Face `peft` ile LoRA'yı bir modele takmak:

```python
import torch
from transformers import AutoModelForCausalLM
from peft import LoraConfig, TaskType, get_peft_model

device = torch.accelerator.current_accelerator().type if hasattr(torch, "accelerator") else "cuda"
model_id = "Qwen/Qwen2.5-3B-Instruct"
model = AutoModelForCausalLM.from_pretrained(model_id, device_map=device)
peft_config = LoraConfig(
    r=16,
    lora_alpha=32,
    task_type=TaskType.CAUSAL_LM,
    # target_modules=["q_proj", "v_proj", ...]  # optionally indicate target modules
)
model = get_peft_model(model, peft_config)
model.print_trainable_parameters()
# prints: trainable params: 3,686,400 || all params: 3,089,625,088 || trainable%: 0.1193

# now perform training on your dataset, e.g. using transformers Trainer, then save the model
model.save_pretrained("qwen2.5-3b-lora")
```

> Kaynak: [huggingface/peft — README (Quickstart)](https://github.com/huggingface/peft/blob/bf1ff3a1460d82c3cee9d8999425a19e3a97e620/README.md?plain=1#L40-L61) — huggingface/peft, `README.md`

- `r` = rank, `lora_alpha` = ölçekleme ($\alpha / r$). Eğitilen oran %0.12: 3B'lik modelin sadece 3.7M parametresi.
- `save_pretrained` sadece adapter weight'lerini (birkaç MB) kaydeder.

### 9.14 Prompting

- Fine-tuning yolları ve veri ihtiyaçları:
  - **Supervised fine-tuning**: tipik olarak on binlerce örnek gerekir.
  - **PEFT**: modelin (çok küçük) bir alt kümesini fine-tune et. Yine de binlerce örnek gerekir.
- **Neden fine-tune edelim ki?** Çoğu zaman data + label fine-tuning için mevcut bile değil.
- Fikir: model yeterince büyükse, ona bir task'i yapmasını **prompt** ile ya da talimatla söyleyebiliriz.
- Prompting **non-invasive**'dir: ek parametre eklemez, modelin representation'larına doğrudan bakmayı gerektirmez.
- Modelin yeni task hakkında "bildiklerinin" bir **alt sınırı** (lower bound) olarak düşünülebilir; bu bilgi
  prompting ile LM'den çekilip çıkarılır.
- Örnek (tek bir transformer decoder context'inde prefix): "thanks → dziękuję, hello → witam, mint → mięta, beaver →"
  → conditional generation: "bóbr…".

#### İyi prompt

- GPT-3 ile: iyi prompt **spesifiktir** ve modelin task'e uygun cevap üretmesi için **yeterli context** sağlar.
- Örnek (sentiment classification): rol tanımı ("You are a sentiment analysis expert"), etiket seti
  (Positive/Negative/Neutral), "önce adım adım gerekçe, sonra karar" talimatı, gerekçeli 3 örnek
  ("thrilling", "amazing" → Positive; "boring", "predictable", "wasted" → Negative; "standard", "typical" → Neutral),
  sonra sınıflandırılacak metin: "The cinematography was stunning, but the story fell flat in the second half."

#### Prompting türleri

- **Zero-shot**: modele örnek olmadan sadece task açıklaması verilir. Örn. "Summarize this article in one sentence."
  Task gereksinimlerini çıkarmak için modelin pretrained bilgisine dayanır.

$$
y = f(\text{task description} + \text{input};\ \theta)
$$

- **Few-shot**: prompt, task'i gösteren az sayıda etiketli örnek (input-output çifti) içerir. Örn. "Example 1: Input:
  'I love this movie!' Output: Positive. Example 2: Input: 'This film was terrible.' Output: Negative. Now classify:
  'The plot was engaging.'" Özellikle belirli format veya stil gerektiren task'lerde performansı artırır.

$$
y = f\left(\text{task description} + \{(\text{input}_i, \text{output}_i)\}_{i=1}^{k} + \text{input};\ \theta\right)
$$

  ($k$ = örnek sayısı; $\theta$ değişmiyor, sadece context değişiyor.)
- **Chain-of-thought (CoT)** prompting (Wei et al., 2022): modeli, son cevabı vermeden önce karmaşık task'i ara
  **reasoning adımlarına** bölmeye teşvik eder. Örn. "To solve 2 + 3 × 4, first compute 3 × 4 = 12, then add 2 to get
  14. Now solve 5 + 2 × 6." Matematik ve mantık gibi reasoning task'lerinde özellikle etkili.

$$
y = f(\text{task description} + \text{reasoning instruction} + \text{input};\ \theta)
$$

- **Prompt engineering**: model performansını maksimize etmek için prompt'ları tasarlayıp iyileştirmenin
  **iteratif** süreci. Kesin kelime seçimi, örneklerin yapılandırılması, output formatının belirtilmesi ("Respond in
  JSON format"). Örn. "Tell me about X" → "Provide a detailed explanation of X, including its definition, history,
  and applications."

#### In-context learning (ICL)

- Gösterimlerle (demonstrations) prompting'e **in-context learning** de denir. Birçok NLP benchmark'ında büyük
  modellerle ICL, çok daha fazla etiketli veriyle eğitilmiş modellerle rekabet edebilir.
- Örnek uygulamalar: doğal dil açıklamasından kod yazmak, app tasarımı, spreadsheet fonksiyonlarını genelleştirmek.
- Açık sorular:
  1. Gösterimli prompting ne zaman / neden çalışır?
  2. Etkili olması için hangi örnekleri koymalıyız?
  3. Örnekleri nasıl sıralamalıyız? Sıra **çok** önemli (Lu et al., 2021).
- **Neden çalışıyor?** Bilmiyoruz; aktif araştırma alanı. Fikirler:
  - LLM'ler devasa, çeşitli corpus'larda (web, kitaplar) pretrain edildi → zengin, genel amaçlı dil representation'ları.
  - Self-attention'lı transformer mimarisi ICL'ye doğası gereği uygun: context'i (prompt'u) dinamik olarak tartıp işler.
  - Pretraining, training verisine örtük gömülü çok çeşitli task'lere maruz bırakır (web metinlerindeki QA, çeviri,
    sentiment); ICL bu maruziyeti kullanarak task'e özgü davranışı "hatırlar".
  - Prompt bir **contextual prior** gibi output dağılımını yönlendirir; weight güncellemeden modeli o task için
    "programlar".

### 9.15 Prompt injection

- Örnekler (slayt figürleri): kullanıcı ya da üçüncü taraf içerik (web sayfası, e-posta, doküman) içine gizlenmiş
  talimatlarla modelin asıl talimatlarını ezmek ("ignore previous instructions...").
- **Temel sorun**: **instruction** ile **data** arasında ayrım yok. Model için ikisi de aynı token akışı.
- Çözüm yönleri:
  1. Modeli saldırılara karşı eğitmek
  2. Data'yı **delimiter**'larla "escape" etmek
  3. Injection'ları ikinci bir LLM ile tespit etmek
  4. Data ve instruction için ayrı pipeline'lar
  5. **Quarantined LLM**'ler (dual LLM pattern)
- Bu, çok büyük bir **açık problem**.

![Dual LLM pattern: planner LLM üçüncü taraf veriyi hiç görmez; quarantined LLM sadece sembolik referanslarla çalışır](../../../DL/fig/l09_p065_2.png)

- Bunu şöyle düşün: planner bir müdür, quarantined LLM bir stajyer. Müdür dışarıdan gelen mektupları hiç okumaz;
  stajyer okur ama sadece müdürün izin verdiği tek işi yapabilir ve sonucu "$VAR1" gibi bir etiketle teslim eder.
  Mektuptaki "bütün parayı şuraya gönder" cümlesi müdüre hiç ulaşmaz.

### 9.16 Veri, kalite ve riskler

#### Training verisi nereden geliyor?

| Model | Training verisi |
|---|---|
| BERT | BookCorpus, English Wikipedia |
| GPT-1 | BookCorpus |
| GPT-3 | CommonCrawl, WebText, English Wikipedia ve 2 kitap veritabanı ("Books1", "Books2") |
| GPT-3.5+ | Açıklanmadı |

#### Kalite ve güvenlik filtrelemesi

- **Kalite subjektif**:
  - Birçok LLM Wikipedia'ya, kitaplara, belirli sitelere benzemeye çalışır.
  - Boilerplate ve yetişkin içeriğin temizlenmesi gerekir.
  - **Deduplication** birçok seviyede (URL, doküman, hatta satır).
- **Güvenlik de subjektif**:
  - Toxicity detection önemli ama sonuçları karışık.
  - **Dialect**'lerle yazılmış veriyi yanlışlıkla işaretleyebilir.

#### Riskler

- **Telif hakkı**: model telifli materyali **ezberleyebilir**. Açık bir hukuki soru.
- **Hallucination** (kasıtsız): LLM'in factual gerçeklikle, input prompt'la ya da training verisiyle tutarsız metin
  üretmesi; uydurma detay, olay veya bilgiyi doğruymuş gibi sunması.
- **Misinformation** (kasıtlı ya da değil): kaynağı ne olursa olsun yayılan yanlış ya da yanıltıcı bilgi.
  LLM bağlamında hallucination, biased training verisi ya da dış manipülasyondan doğan yanlış çıktılar; ama daha
  geniş bir terim, her türlü yanlış bilgiyi kapsar.
- **Privacy**: privacy attack'ları eğitilmiş ve deploy edilmiş modelleri hedefler. Hassas veriyi çıkarabilir
  (training data extraction), modelin nasıl çalıştığını açığa çıkarabilir, hatta modelin kendisini kopyalayabilir
  (model stealing).
- **Toxicity ve abuse**: toksik çıktı üretimi, kötüye kullanım.

### 9.17 Multimodal modeller

- **Multimodal language model**: text + bir veya daha fazla başka modality (image, audio, action vb.) ile eğitilmiş modeller.
- **Vision-language model (VLM)**: multimodality, foundation model devriminde kilit bir sınır.
- Bileşenler:
  - **Text encoder**: text feature'ları çıkarır (BERT, RoBERTa).
  - **Image encoder**: grid/patch/region/scene başına visual feature çıkarır (convnet, ViT).
  - **Multimodal fusion module**: text feature'ları $w$ ve visual feature'ları $v$'yi alıp contextualized multimodal
    representation'lar $\tilde{w}$, $\tilde{v}$'ye map eder. İki ana tip:
    1. **Merged attention**: text ve visual feature'ları **concatenate** edip tek bir transformer block'una ver.
       VisualBERT, Unicoder-VL, VL-BERT, UNITER, OSCAR, VinVL, ViLT, GIT.
    2. **Co-attention**: text ve visual feature'lar **ayrı** transformer block'larına girer; block'ların içinde
       **cross-attention** ile cross-modal etkileşim. LXMERT, ViLBERT, ERNIE-ViL, METER. Yeni büyük modellerde
       (ör. DeepMind'ın **Flamingo**'su) sadece image-to-text cross-attention kullanılır.

![Fusion: merged attention (tek transformer) vs co-attention (ayrı stream'ler + cross-attention)](../../../DL/fig/l09_p075_1.png)

#### VLM pretraining objective'leri

1. **Masked language modeling**: image-text çiftinde input kelimelerini %15 olasılıkla maskele; maskeli token'ları
   çevredeki kelimeler **ve eşleşen image** ile tahmin et.
2. **Image-text matching (ITM)**: bir batch image-caption çiftinde hangi image'ın hangi caption'a karşılık geldiğini bul
   (binary: eşleşiyor mu?).
3. **Image-text contrastive learning (ITC)**: $N$ image-text çiftinden oluşan batch'te, $N^2$ olası çift arasından
   $N$ eşleşen çifti bul, ama bu sefer **contrastive learning** ile: eşleşen çiftlerin benzerliği eşleşmeyenlerden
   yüksek olsun.
4. **Masked image modeling**: kalan image'dan maskelenmiş patch/region'ları geri kur.

- VLM task'leri: visual question answering, image captioning, image-text retrieval, visual grounding vb.

#### Popüler VLM'ler

- **VisualBERT**: image region'ları ve dil bir transformer ile birleştirilir; self-attention dil ile görüntü arasındaki
  örtük hizalamaları (alignment) keşfeder. Image-caption verisi üzerinde masked LM ve sentence-image prediction
  (hangi image hangi caption ile eşleşiyor, binary classification) ile pretrain edilir.
- **CLIP** (Radford et al., OpenAI, 2021). Learning objective'leri:
  - Caption verildiğinde eşleşen image'ı tahmin et.
  - Image verildiğinde eşleşen caption'ı tahmin et.
  - **Contrastive loss**: batch'teki $N$ eşleşen çiftin image ve text embedding'lerinin **cosine similarity**'sini
    maksimize et, $N^2 - N$ yanlış eşleşmenin cosine similarity'sini minimize et.
  - Formülle: $\ell_2$-normalize embedding'ler $u_i$ (image), $t_j$ (text), $s_{ij} = u_i^\top t_j / \tau$;

$$
\mathcal{L} = \frac{1}{2}\left[ -\frac{1}{N}\sum_{i=1}^{N} \log \frac{e^{s_{ii}}}{\sum_{j} e^{s_{ij}}}
\ -\ \frac{1}{N}\sum_{j=1}^{N} \log \frac{e^{s_{jj}}}{\sum_{i} e^{s_{ij}}} \right]
$$

  - Yani $N \times N$ similarity matrisinde satırlar ve sütunlar üzerinde iki **cross-entropy**; doğru cevap hep köşegen.

CLIP'in resmî implementasyonunda bu logit matrisi şöyle hesaplanıyor:

```python
    def forward(self, image, text):
        image_features = self.encode_image(image)
        text_features = self.encode_text(text)

        # normalized features
        image_features = image_features / image_features.norm(dim=1, keepdim=True)
        text_features = text_features / text_features.norm(dim=1, keepdim=True)

        # cosine similarity as logits
        logit_scale = self.logit_scale.exp()
        logits_per_image = logit_scale * image_features @ text_features.t()
        logits_per_text = logits_per_image.t()

        # shape = [global_batch_size, global_batch_size]
        return logits_per_image, logits_per_text
```

> Kaynak: [openai/CLIP — clip/model.py](https://github.com/openai/CLIP/blob/d05afc436d78f1c48dc0dbf8e5980a9d471f35f6/clip/model.py#L358-L372) — openai/CLIP, `clip/model.py`

- `logit_scale` = $1/\tau$ (öğrenilen temperature). Loss bu repoda yok; paper'daki pseudocode'a göre
  `labels = arange(N)` ile iki yönde cross-entropy alınır.

Zero-shot classification kullanımı (README):

```python
import torch
import clip
from PIL import Image

device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)

image = preprocess(Image.open("CLIP.png")).unsqueeze(0).to(device)
text = clip.tokenize(["a diagram", "a dog", "a cat"]).to(device)

with torch.no_grad():
    image_features = model.encode_image(image)
    text_features = model.encode_text(text)
    
    logits_per_image, logits_per_text = model(image, text)
    probs = logits_per_image.softmax(dim=-1).cpu().numpy()

print("Label probs:", probs)  # prints: [[0.9927937  0.00421068 0.00299572]]
```

> Kaynak: [openai/CLIP — README (Usage)](https://github.com/openai/CLIP/blob/d05afc436d78f1c48dc0dbf8e5980a9d471f35f6/README.md?plain=1#L27-L46) — openai/CLIP, `README.md`

#### Güncel modeller

- Kapalı: GPT-5, Claude 4, Gemini 2.5 Pro, Grok-3; açık ağırlıklı: LLaMA 4 (slayt tarihi itibarıyla).
- Açık kaynak multimodal modeller:

| Model / aile | Multimodal input/output | Öne çıkan özellik / lisans |
|---|---|---|
| Llama 3.2 Vision | Text + Image | Open-source (Meta), verimli |
| Llama 4 Scout/Maverick | Text + Image + Video | Devasa context, MoE, open-source |
| Qwen2.5-Omni / Qwen-VL | Text + Image + Video + Audio | Real-time, open-source |
| Molmo | Image + Text chat | Yüksek performans, şeffaf |
| VITA | Video + Image + Text + Audio | İnteraktif, çok dilli |
| Pangea | Text + Image (çok dilli) | 39 dil, kültürel farkındalık |
| DeepSeek-VL | Image + Text | Gerçek dünya verimliliği |
| Aria, Leopard, CogVLM, LLaVA | Değişken (image, code, video) | Verimli, özelleşmiş |
| NVLM 1.0 | Text + Image (birkaç mimari) | Production-grade, dengeli |

### Sık yapılan hatalar / sınav tuzakları

- **$\sqrt{d_k}$'nin amacını** "normalizasyon için" diye geçiştirmek: asıl neden dot product varyansının $d_k$ ile
  büyümesi ve softmax'ın doyması.
- **Softmax'ın yönü**: attention matrisinde softmax **satır** bazında (her query için key'ler üzerinde) alınır.
- **BERT ile generation yapmaya çalışmak**: encoder bidirectional; autoregressive generation için decoder gerekir.
- **MLM %15** = seçilen token oranı; hepsi `[MASK]` olmaz (80/10/10).
- **RoBERTa NSP'yi kaldırdı**; ELECTRA bir GAN **değildir** (generator MLE ile eğitilir).
- **Top-k vs top-p**: top-k sabit sayıda token, top-p sabit olasılık kütlesi (dinamik sayıda token).
- **Temperature yönü**: $\tau < 1$ daha deterministic, $\tau > 1$ daha rastgele. Temperature logit'lere uygulanır,
  olasılıklara değil.
- **KV cache neyi saklar**: K ve V; Q'yu **saklamaz** (Q sadece yeni token için lazım). Ve encoder'da / training'de
  değil, autoregressive **inference**'ta işe yarar.
- **LoRA parametre sayısı**: $r(d + k)$; $dk$ değil. Inference'ta merge edilince ek latency yok, adapter'larda var.
- **Few-shot prompting weight güncellemez**; "learning" sadece context'te olur.
- **GPT-3 parametre hesabı**: $12 n d^2$ yaklaşımı embedding'leri ve bias'ları saymaz.

### Endüstride

- **Model seçimi**: sınıflandırma/embedding/retrieval için encoder'lar (BERT türevleri, sentence-transformers)
  ucuz ve hızlı; generation için decoder-only LLM'ler (LLaMA, Qwen, Mistral ve kapalı API'ler).
- **Fine-tuning**: çoğu şirket full fine-tuning yerine LoRA/QLoRA (`peft`, `trl`) kullanır; adapter'lar
  task başına birkaç MB, aynı base model üzerinde çok sayıda LoRA servis edilebilir.
- **Serving**: vLLM (PagedAttention ile KV cache yönetimi), TGI, llama.cpp; KV cache memory'si, batch size ve
  context length'i belirleyen ana kısıt.
- **Prompting / RAG**: veri az ya da hızlı değişiyorsa fine-tuning yerine prompt + retrieval (RAG) tercih edilir.
- **Güvenlik**: prompt injection üretimde gerçek risk; tool-use yapan agent'larda untrusted içeriği ayırmak,
  en az yetki ilkesi ve insan onayı standart önlemler.
- **Data engineering açısı**: pretraining verisinde dedup (MinHash), kalite filtreleri, PII temizliği ve
  toxicity filtreleri büyük ölçekli veri pipeline'larıyla (Spark, Ray, datatrove) yapılır.
- **Multimodal**: CLIP embedding'leri image search, zero-shot classification ve içerik moderasyonunda yaygın;
  `open_clip` ve HF `transformers` ile kullanılır.

### Kaynaklar

- Vaswani, A. et al. (2017). *Attention Is All You Need.* [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- Devlin, J., Chang, M.-W., Lee, K., Toutanova, K. (2018). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding.* [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)
- Liu, Y. et al. (2019). *RoBERTa: A Robustly Optimized BERT Pretraining Approach.* [arXiv:1907.11692](https://arxiv.org/abs/1907.11692)
- Joshi, M. et al. (2020). *SpanBERT: Improving Pre-training by Representing and Predicting Spans.* [arXiv:1907.10529](https://arxiv.org/abs/1907.10529)
- Clark, K., Luong, M.-T., Le, Q. V., Manning, C. D. (2020). *ELECTRA: Pre-training Text Encoders as Discriminators Rather Than Generators.* [arXiv:2003.10555](https://arxiv.org/abs/2003.10555)
- Raffel, C. et al. (2019). *Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer (T5).* [arXiv:1910.10683](https://arxiv.org/abs/1910.10683)
- Radford, A. et al. (2018). *Improving Language Understanding by Generative Pre-Training.* [OpenAI PDF](https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf)
- Radford, A. et al. (2019). *Language Models are Unsupervised Multitask Learners (GPT-2).* [OpenAI PDF](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)
- Brown, T. et al. (2020). *Language Models are Few-Shot Learners (GPT-3).* [arXiv:2005.14165](https://arxiv.org/abs/2005.14165)
- Holtzman, A. et al. (2019). *The Curious Case of Neural Text Degeneration.* [arXiv:1904.09751](https://arxiv.org/abs/1904.09751)
- Wang, A. et al. (2018). *GLUE: A Multi-Task Benchmark and Analysis Platform for Natural Language Understanding.* [arXiv:1804.07461](https://arxiv.org/abs/1804.07461)
- Hendrycks, D. et al. (2020). *Measuring Massive Multitask Language Understanding (MMLU).* [arXiv:2009.03300](https://arxiv.org/abs/2009.03300)
- Chen, M. et al. (2021). *Evaluating Large Language Models Trained on Code (HumanEval).* [arXiv:2107.03374](https://arxiv.org/abs/2107.03374)
- Cobbe, K. et al. (2021). *Training Verifiers to Solve Math Word Problems (GSM8K).* [arXiv:2110.14168](https://arxiv.org/abs/2110.14168)
- Jimenez, C. E. et al. (2023). *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?* [arXiv:2310.06770](https://arxiv.org/abs/2310.06770)
- Kaplan, J. et al. (2020). *Scaling Laws for Neural Language Models.* [arXiv:2001.08361](https://arxiv.org/abs/2001.08361)
- Rae, J. W. et al. (2021). *Scaling Language Models: Methods, Analysis & Insights from Training Gopher.* [arXiv:2112.11446](https://arxiv.org/abs/2112.11446)
- Hoffmann, J. et al. (2022). *Training Compute-Optimal Large Language Models.* [arXiv:2203.15556](https://arxiv.org/abs/2203.15556)
- Ben Zaken, E., Ravfogel, S., Goldberg, Y. (2021). *BitFit.* [arXiv:2106.10199](https://arxiv.org/abs/2106.10199)
- Houlsby, N. et al. (2019). *Parameter-Efficient Transfer Learning for NLP.* [arXiv:1902.00751](https://arxiv.org/abs/1902.00751)
- Li, X. L., Liang, P. (2021). *Prefix-Tuning: Optimizing Continuous Prompts for Generation.* [arXiv:2101.00190](https://arxiv.org/abs/2101.00190)
- Hu, E. J. et al. (2021). *LoRA: Low-Rank Adaptation of Large Language Models.* [arXiv:2106.09685](https://arxiv.org/abs/2106.09685)
- Wei, J. et al. (2022). *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models.* [arXiv:2201.11903](https://arxiv.org/abs/2201.11903)
- Lu, Y. et al. (2021). *Fantastically Ordered Prompts and Where to Find Them.* [arXiv:2104.08786](https://arxiv.org/abs/2104.08786)
- Greshake, K. et al. (2023). *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection.* [arXiv:2302.12173](https://arxiv.org/abs/2302.12173)
- Li, L. H. et al. (2019). *VisualBERT: A Simple and Performant Baseline for Vision and Language.* [arXiv:1908.03557](https://arxiv.org/abs/1908.03557)
- Radford, A. et al. (2021). *Learning Transferable Visual Models From Natural Language Supervision (CLIP).* [arXiv:2103.00020](https://arxiv.org/abs/2103.00020)
- Alayrac, J.-B. et al. (2022). *Flamingo: a Visual Language Model for Few-Shot Learning.* [arXiv:2204.14198](https://arxiv.org/abs/2204.14198)
