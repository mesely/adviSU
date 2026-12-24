---
course: NLP
course_title: "Natural Language Processing"
title: "Week 12 — Large Language Models: Architectures, Sampling, Pretraining, Finetuning"
language: tr
source: NLP/28_week12_large_language_models.md
covers:
  - "LM → LLM; üç LLM mimarisi (encoder, encoder-decoder, decoder-only) ve language modeling head."
  - "NLP görevlerini **next word prediction**'a çevirmek (sentiment, QA, summarization / tl;dr)."
  - "Decoding: greedy, random sampling, quality–diversity trade-off, top-k, top-p (nucleus), temperature."
  - "Pretraining: self-supervised eğitim, cross-entropy loss, teacher forcing; pretraining verisi (Common Crawl, C4, The Pile), kalite/güvenlik, telif ve gizlilik."
  - "Finetuning türleri (continued pretraining, PEFT/LoRA, classification head, SFT); değerlendirme (perplexity vb.), scaling ve KV cache; LLM'lerin zararları."
  - "Hugging Face (`generate`, `Trainer`, `peft`, `trl`) ve NumPy ile sampling kodu."
sections:
  - {line: 48, title: "Isınma — Week 11 egzersizi"}
  - {line: 56, title: "Language models → Large language models"}
  - {line: 69, title: "Transformer parts and types (hatırlatma)"}
  - {line: 88, title: "Three architectures for LLMs"}
  - {line: 121, title: "Many NLP tasks can be turned into tasks of predicting words!"}
  - {line: 161, title: "Sampling for LLM generation"}
  - {line: 332, title: "Pretraining LLMs"}
  - {line: 384, title: "Pretraining data for LLMs"}
  - {line: 423, title: "Finetuning"}
  - {line: 573, title: "Evaluation of LLMs"}
  - {line: 644, title: "Scalability"}
  - {line: 652, title: "Harms of LLMs"}
  - {line: 660, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 671, title: "Endüstride"}
  - {line: 678, title: "Pratik"}
  - {line: 692, title: "Kaynaklar"}
---

## Week 12 — Large Language Models: Architectures, Sampling, Pretraining, Finetuning

**Bu bölümde:**

- LM → LLM; üç LLM mimarisi (encoder, encoder-decoder, decoder-only) ve language modeling head.
- NLP görevlerini **next word prediction**'a çevirmek (sentiment, QA, summarization / tl;dr).
- Decoding: greedy, random sampling, quality–diversity trade-off, top-k, top-p (nucleus), temperature.
- Pretraining: self-supervised eğitim, cross-entropy loss, teacher forcing; pretraining verisi (Common Crawl, C4, The Pile), kalite/güvenlik, telif ve gizlilik.
- Finetuning türleri (continued pretraining, PEFT/LoRA, classification head, SFT); değerlendirme (perplexity vb.), scaling ve KV cache; LLM'lerin zararları.
- Hugging Face (`generate`, `Trainer`, `peft`, `trl`) ve NumPy ile sampling kodu.

> Bu bölüm için öğrencinin kendi notu yok; içerik Week 12 slaytlarından (J&M Chapters 7–9 figürleri) yazıldı. Masked LM'ler, prompting ve alignment bir sonraki parçada.

**Learning goals (Week 12):** (1) Describe how large language models work, (2) explain causal and bidirectional language models, (3) understand how pretraining and finetuning works, (4) discuss potential harms of LLMs, (5) learn model alignment and prompting.

### Isınma — Week 11 egzersizi

**Exercise:** XOR ağında (her katmanda ReLU) input $[3, 2]$ için çıktı?

- $h_1 = \text{ReLU}(3 \cdot 1 + 2 \cdot 1 + 1 \cdot 0) = 5$
- $h_2 = \text{ReLU}(3 \cdot 1 + 2 \cdot 1 + 1 \cdot (-1)) = 4$
- $y_1 = \text{ReLU}(5 \cdot 1 + 4 \cdot (-2) + 1 \cdot 0) = \text{ReLU}(-3) = 0$

### Language models → Large language models

- **Language model:** doğal dillerin istatistiksel temsili; çoğunlukla **next word prediction** için.
- **Basit n-gram modelleri** (Week 4):
    - Kelime dizilerine olasılık atar.
    - Olası sonraki kelimeleri **sample** ederek metin üretir.
    - Çok miktarda metinden hesaplanan **sayımlarla** eğitilir.
- **Large language models** — hâlâ LM, bazı farklarla:
    - Kelime dizilerine olasılık atar.
    - Olası sonraki kelimeleri sample ederek metin üretir.
    - **Sonraki kelimeyi tahmin etmeyi öğrenerek** eğitilir (sayım değil, neural network + gradient descent).
- **Sadece kelime tahmini için pretrain edilir** ama bu sırada **çok miktarda faydalı dil bilgisi** öğrenir — çünkü (yine) çok, ama çok daha büyük ölçekte metinle eğitilir.

### Transformer parts and types (hatırlatma)

- **Encoder:** input'un temsilini oluşturur — input'tan anlama.
- **Decoder:** encoder'ın temsili ve diğer input'larla output üretir.
- **Encoder-only:** anlama görevleri (NER, sentence classification), üretim yok. **Decoder-only:** sadece üretken görevler (text generation). **Encoder-decoder (seq2seq):** input bilgisine dayalı üretim (machine translation).

#### Language modeling head

- Temel transformer mimarisinin **üstüne** language modeling'e özel olarak eklenir.
- Son katmanın output embedding'ini ($h^L_N$, boyut $d$) **sonraki kelime için olasılıklara** çevirir:

$$
\mathbf{u} = h^L_N\, E^{\top} \in \mathbb{R}^{1 \times |V|}
\qquad
\mathbf{y} = \text{softmax}(\mathbf{u})
$$

- $E^{\top}$ ("unembedding" katmanı): genelde input embedding matrisi $E$'nin transpozu (**weight tying**). $\mathbf{u}$'ya **logits** denir.

### Three architectures for LLMs

| Mimari | Örnekler | Nasıl eğitilir / ne için? |
|---|---|---|
| **Decoders** | GPT, Claude, Llama, Mixtral | Soldan sağa next-word prediction; üretim |
| **Encoders** | BERT ailesi, HuBERT | İki yönlü bağlamdan kelime tahmini; sınıflandırma, embedding |
| **Encoder-decoders** | Flan-T5, Whisper, BART | Bir diziden başka bir diziye eşleme |

#### Encoders

- **Her iki taraftaki** ("past" ve "future") kelimelerden kelime tahmin ederek eğitilir.
- Genelde **supervised classification** görevleri için **finetune** edilir; embedding'leri sınıflandırmaya input olarak kullanılır.
- Çok sayıda versiyon; en popülerlerinden biri **BERT** — **Masked Language Models (MLMs)** (sonraki parçada).

#### Encoder-decoders (seq2seq)

- Bir diziden başka bir diziye eşlemek üzere eğitilir.
- Input'tan bilgi çıkarıp bu bilgiyle output üretmemiz gerektiğinde popüler:
    - **Machine translation:** bir dilden diğerine.
    - **Speech recognition:** akustikten kelimelere (Whisper).

![Sutskever et al. (2014) seq2seq: LSTM önce girdi cümlesi "A B C"yi okuyor, <EOS>'tan sonra çıktı cümlesi "W X Y Z"yi kelime kelime üretiyor; her ürettiği kelime bir sonraki adımın girdisi.](../../../NLP/fig/nlpB_paper_sutskever2014_fig1.png)

> Figür: Sutskever, Vinyals & Le (2014), *Sequence to Sequence Learning with Neural Networks*, Figure 1 — [arXiv:1409.3215](https://arxiv.org/abs/1409.3215)

- Figürdeki ilk encoder-decoder (seq2seq) çiziminde encoder ve decoder LSTM'di ve tüm girdi cümlesi tek bir sabit boyutlu vektöre (son gizli durum) sıkıştırılıyordu; uzun cümlelerde bu darboğaz olduğu için attention (Bahdanau et al., 2015) ve sonra Transformer encoder-decoder (Vaswani et al., 2017) geldi. Paper'ın bir hilesi de kaynak cümleyi **ters sırada** okumaktı.

#### Decoder-only models

- **Halkın çoğunun etkileşime girdiği LLM'ler bunlar!** ChatGPT, Gemini, Claude vb.
- Diğer adları: **causal LLMs**, **autoregressive LLMs**, **left-to-right LLMs**.
- Kelimeleri **soldan sağa** tahmin eder.

### Many NLP tasks can be turned into tasks of predicting words!

- Görevimizi, **sonraki kelimeyi tahmin etmenin bize cevabı verdiği** bir şekle sokabilirsek — voilà! Cevabı LLM'den alırız.
- Çünkü LLM'ler sonraki kelimeyi tahmin etmek için **çok iyi** eğitildi.
- (Dersin geri kalanında "LLM" = **decoder-only** mimari.)

#### Conditional generation

- **Önceki metne koşullu metin üretimi:** bir **prefix text** (*So long and thanks for*) verilir, model **completion text**'i (*all the ...*) token token üretir; her üretilen token bir sonraki adımda input'a eklenir.

$$
P(w_1, \dots, w_n) = \prod_{i=1}^{n} P(w_i \mid w_{<i})
$$

#### NLP tasks cast as word prediction

**Sentiment analysis:** *"I like Jackie Chan"*

1. LM'e şu string'i ver: *The sentiment of the sentence "I like Jackie Chan" is:*
2. Sonraki kelime olarak ne hesapladığına bak:

$$
P(\text{positive} \mid \text{The sentiment of the sentence ``I like Jackie Chan'' is:})
\quad \text{vs} \quad
P(\text{negative} \mid \dots)
$$

- Hangisi daha olasıysa o sınıf.

**Question answering:** *"Who wrote the book 1984?"*

- Şu string'i ver ve sonraki kelimelerle iterasyon yap:
    - $P(w \mid \text{Q: Who wrote the book ``1984''? A:})$ → *George*
    - $P(w \mid \text{Q: Who wrote the book ``1984''? A: George})$ → *Orwell*

**Summarization (tl;dr):**

- Uzun metni (*Original Story*: *The only ... Kyle Waring will ...*) ver, ardından **delimiter** olarak *tl;dr* ekle; model özeti (*Kyle Waring ...*) üretir.
- İnternette *tl;dr* ("too long; didn't read") sonrası genelde özet geldiği için model bunu pretraining'den öğrenmiş (Radford et al., 2019 — GPT-2).

### Sampling for LLM generation

#### Decoding and sampling

- **Decoding:** modelin olasılıklarına dayanarak üretilecek kelimeyi **seçmek**.
- **Greedy decoding:** her adımda **en yüksek olasılıklı** kelimeyi seç.

$$
\hat{w}_t = \underset{w \in V}{\operatorname{argmax}}\ P(w \mid w_{<t})
$$

- LLM'lerde pek istenmez:
    - Tanım gereği **çok jenerik** (generic) metin üretir.
    - **Çok tekrarlı** (repetitive): sık kelimeler olasılıklara hakim.
    - Deterministiktir — aynı prompt hep aynı çıktı.

#### Sampling

- LLM'lerde decoding için **en yaygın** yöntem.
- Shannon yöntemiyle **unigram sampling**'den bahsetmiştik (Week 4) — benzer mantık.
- Modelin kelimeler üzerindeki dağılımından **sample** al: rastgele kelimeleri modelin atadığı olasılıklara göre seç.
- Her token'dan sonra, **önceki seçimlerimize koşullu** olasılıklara göre yeni kelime sample et (bu olasılığı transformer LM verir).

**Random sampling:**

$$
\begin{aligned}
&i \leftarrow 1 \\
&w_i \sim P(w) \\
&\textbf{while } w_i \ne \text{EOS:}\quad i \leftarrow i + 1;\ \ w_i \sim P(w_i \mid w_{<i})
\end{aligned}
$$

- İlk kelime (bağlam yoksa) unigram olasılığıyla; sonrakiler **tüm önceki kelimelere** bağlı.

#### Challenges of random sampling

- Çoğunlukla mantıklı ve olası kelimeler üretse de dağılımın **kuyruğunda** (tail) çok sayıda **nadir kelime** var.
- Tek tek olası değiller ama **toplamda** olasılık kütlesinin büyük bir kısmını oluşturuyorlar.
- Yeterince sık seçilip **tuhaf cümleler** ortaya çıkarabiliyorlar.

#### Quality vs diversity trade-off

| Öncelik | + | − |
|---|---|---|
| **Yüksek olasılıklı** kelimeler | **Quality:** daha doğru, tutarlı, factual | **Diversity:** sıkıcı, tekrarlı |
| **Orta olasılıklı** kelimeler | **Diversity:** daha yaratıcı, çeşitli | **Quality:** daha az factual, tutarsız |

#### Top-k sampling (Fan et al., 2018)

1. Kelime sayısı $k$'yı seç.
2. Vocabulary $V$'deki her kelime için LM ile bağlam verildiğinde olasılığını hesapla.
3. Kelimeleri olasılığa göre sırala, **ilk $k$**'yı tut.
4. Skorları bu $k$ kelime üzerinde **yeniden normalize** et → olasılık dağılımı.
5. Bu dağılımdan rastgele bir kelime sample et.

- **$k = 1$ → greedy decoding!**
- Top-k bazen en olası olmayan bir kelimeyi seçer; ama seçilen kelime **tutarlı ve kaliteli olacak kadar olası**dır.
- Greedy'den **daha fazla çeşitlilik** üretir.

#### Top-p sampling (nucleus sampling) — Holtzman et al., 2020

- Top-k'da $k$ **sabit**; farklı durumlarda bu $k$ kelime çok farklı olasılık kütlesi kapsayabilir (dağılım sivriyse $k=50$ çok fazla, düzse çok az).
- **Fikir:** sabit sayıda kelime yerine olasılık kütlesinin **en üstteki $p$ yüzdesini** tut.
- Kümülatif olasılığı $p$'yi geçen **en küçük kelime kümesini** seç:

$$
V^{(p)} = \text{the smallest } V' \subseteq V \text{ such that } \sum_{w \in V'} P(w \mid w_{<t}) \ge p
$$

#### Temperature sampling

- Dağılımı **kesmek (truncate)** yerine **yeniden şekillendir** (reshape).
- **Termodinamikten sezgi:**
    - **Yüksek sıcaklıktaki** bir sistem esnektir ve birçok olası durumu keşfedebilir.
    - **Düşük sıcaklıktaki** bir sistem daha düşük enerjili (daha iyi) durumların bir alt kümesini keşfetme eğilimindedir.
- **Düşük temperature** ($\tau \le 1$) sampling'de yumuşak bir şekilde:
    - En olası kelimelerin olasılığı **artar**,
    - Nadir kelimelerin olasılığı **azalır**.
- **Logit**'i softmax'tan önce bir temperature parametresi $\tau$'ya böl (logit: vocabulary'deki her kelime için skor vektörü):

$$
\mathbf{y} = \text{softmax}(\mathbf{u}) \quad \Longrightarrow \quad \mathbf{y} = \text{softmax}(\mathbf{u} / \tau), \qquad 0 < \tau \le 1
$$

- $\tau$ 1'e yakınsa dağılım pek değişmez.
- $\tau$ küçüldükçe softmax'a giren skorlar **büyür**; softmax yüksek değerleri 1'e, düşükleri 0'a iter → dağılım **daha greedy**.
- $\tau \to 0$: en olası kelimenin olasılığı → 1 (greedy).
- **Yüksek temperature → daha esnek** (yaratıcı); **düşük temperature → daha iyi durumlara kısıtlı**. ($\tau > 1$ dağılımı düzleştirir.)

Sampling stratejilerinin küçük bir sayısal demosu:

```python
import numpy as np

vocab  = ["the", "a", "cat", "dog", "zebra", "aardvark"]
logits = np.array([3.0, 2.5, 2.0, 1.5, 0.2, -1.0])

def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()

def temperature(logits, tau):
    return softmax(logits / tau)                 # tau < 1 -> daha "greedy"

def top_k(probs, k):
    keep = np.argsort(probs)[::-1][:k]           # en olası k kelime
    p = np.zeros_like(probs); p[keep] = probs[keep]
    return p / p.sum()                           # yeniden normalize et

def top_p(probs, p_thr):
    order = np.argsort(probs)[::-1]
    cum = np.cumsum(probs[order])
    n = np.searchsorted(cum, p_thr) + 1          # kütlesi >= p olan en küçük küme
    p = np.zeros_like(probs); p[order[:n]] = probs[order[:n]]
    return p / p.sum()

probs = softmax(logits)
print(np.round(probs, 3))                        # [0.439 0.266 0.162 0.098 0.027 0.008]
print(np.round(temperature(logits, 0.5), 3))     # [0.642 0.236 0.087 0.032 0.002 0.   ]
print(np.round(top_k(probs, 3), 3))              # [0.506 0.307 0.186 0.    0.    0.   ]
print(np.round(top_p(probs, 0.9), 3))            # [0.455 0.276 0.167 0.102 0.    0.   ]
rng = np.random.default_rng(0)
print(vocab[rng.choice(len(vocab), p=top_p(probs, 0.9))])
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (çıktılar çalıştırılarak doğrulandı).

Hugging Face `generate` ile greedy vs sampling:

```py
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from accelerate import Accelerator

device = Accelerator().device

tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-2-7b-hf")
inputs = tokenizer("Hugging Face is an open-source company", return_tensors="pt").to(device)

model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf", dtype=torch.float16
).to(device)
# explicitly set to default length because Llama2 generation length is 4096
outputs = model.generate(**inputs, max_new_tokens=20)
tokenizer.batch_decode(outputs, skip_special_tokens=True)
```

```py
# explicitly set to 100 because Llama2 generation length is 4096
outputs = model.generate(**inputs, max_new_tokens=50, do_sample=True, num_beams=1)
tokenizer.batch_decode(outputs, skip_special_tokens=True)
```

> Kaynak: [Generation strategies — Hugging Face Transformers docs](https://huggingface.co/docs/transformers/generation_strategies) — [huggingface/transformers, docs/source/en/generation_strategies.md, L33-L71](https://github.com/huggingface/transformers/blob/11bdab8bc2c8cea8bd7d34eb3fdc4e64f969333d/docs/source/en/generation_strategies.md#L33-L71) (uyarlanmıştır: `from_pretrained` satırı 100 karakter sınırı için bölündü, ikinci blokta tekrar eden import/yükleme satırları çıkarıldı, örnek çıktılar atlandı)

- Greedy, `generate`'in **varsayılanı**. Sampling için `do_sample=True`; top-k / top-p / temperature `GenerationConfig` parametreleriyle verilir:

```py
from transformers import AutoModelForCausalLM, GenerationConfig

model = AutoModelForCausalLM.from_pretrained("my_account/my_model")
generation_config = GenerationConfig(
    max_new_tokens=50, do_sample=True, top_k=50, eos_token_id=model.config.eos_token_id
)
```

> Kaynak: [Text generation — Hugging Face Transformers docs](https://huggingface.co/docs/transformers/llm_tutorial) — [huggingface/transformers, docs/source/en/llm_tutorial.md, L108-L115](https://github.com/huggingface/transformers/blob/11bdab8bc2c8cea8bd7d34eb3fdc4e64f969333d/docs/source/en/llm_tutorial.md#L108-L115)

- Aynı dokümandaki "Common Options" tablosu: `temperature` yüksek (>0.8) değerler yaratıcı görevler, düşük (<0.4) değerler "düşünme" gerektiren görevler için; `do_sample=True` gerektirir. Nucleus sampling için `top_p=0.9` gibi bir değer verilir.

### Pretraining LLMs

- **Sorular:** Bir transformer'ı LM olacak şekilde nasıl eğitiriz? Hangi veri setleri? Hangi algoritmalar?
- **Pretraining** — LM'lerin şaşırtıcı performansının sebebi:
    1. Bir transformer modelini **devasa miktarda metin** üzerinde pretrain et.
    2. Yeni görevlere uygula.

#### Self-supervised training algorithm

- Veri çok büyük → geleneksel supervised yöntemler (elle etiketleme) kolay değil.
- Transformer'ı sadece **sonraki kelimeyi tahmin edecek** şekilde eğitiriz.
- **Self-supervised:** label olarak sadece **bir sonraki kelimeyi** kullanır (etiket metnin kendisinden gelir).
- Algoritma:
    1. Bir metin corpus'u al.
    2. Her zaman adımı $t$'de:
        - Modelden sonraki kelimeyi tahmin etmesini iste.
        - Bu tahmindeki hatayı minimize edecek şekilde modeli **gradient descent** ile eğit.

#### Intuition for the loss function — cross-entropy

- Yine aynı loss: **cross-entropy loss**.
- İdeal olarak model doğru kelime $w$'ya yüksek olasılık atamalı → model $w$'ya **çok düşük** olasılık atarsa loss **yüksek** olsun istiyoruz.
- **CE loss:** modelin doğru sonraki kelime $w$'ya atadığı olasılığın **negatif log**'u.
- Model $w$'ya düşük olasılık atarsa, ağırlıkları $w$'ya daha yüksek olasılık atayacak yönde hareket ettiririz.

$$
L_{CE} = -\sum_{w \in V} \mathbf{y}_t[w] \log \hat{\mathbf{y}}_t[w]
$$

- CE loss: doğru olasılık dağılımı ile tahmin edilen dağılım arasındaki fark.
- Sonraki kelimeyi biliyoruz → $\mathbf{y}_t$ gerçek kelime için **1**, diğerleri için **0** (one-hot).
- Toplamda biri hariç tüm terimler sıfırla çarpılır; geriye modelin **doğru sonraki kelimeye** atadığı log olasılık kalır:

$$
L_{CE}(\hat{\mathbf{y}}_t, \mathbf{y}_t) = -\log \hat{\mathbf{y}}_t[w_{t+1}]
$$

#### Teacher forcing

- Loss'u hesaplarken her adımda sonraki kelime için **doğru geçmişi (gold history)** veririz.
- Modelin daha önce **ne tahmin ettiğini tutmayız**; bir sonraki kelimeyi hesaplarken gerçek metni kullanırız.
- Buna **teacher forcing** denir. (Bu sayede tüm pozisyonlar **paralel** eğitilebilir.)

#### Training a transformer language model

- Input: *So long and thanks for* → her pozisyonda LM head sonraki token için dağılım verir.
- Pozisyon 1'in loss'u $-\log \hat{y}_{\text{long}}$, pozisyon 2'nin $-\log \hat{y}_{\text{and}}$, ..., pozisyon 4'ün $-\log \hat{y}_{\text{for}}$ vs.; dizinin loss'u bunların **ortalaması**:

$$
L = \frac{1}{T} \sum_{t=1}^{T} L_{CE}(\hat{\mathbf{y}}_t, \mathbf{y}_t)
$$

### Pretraining data for LLMs

- LLM'ler **ağırlıklı olarak web** üzerinde eğitilir!
- **Common Crawl:** kâr amacı gütmeyen Common Crawl'un ürettiği, milyarlarca sayfalık web snapshot'ları.
- **Colossal Clean Crawled Corpus (C4)** (Raffel et al., 2020): ~**156 milyar token** İngilizce (slaytta ~150B); filtrelenmiş Common Crawl. İçeriği belgeleyen çalışmaya göre (Dodge et al., 2021) en çok token gelen domain'ler **patent metinleri, Wikipedia ve haber siteleri**.
- **The Pile** (Gao et al., 2020): 825 GiB'lık, 22 alt-corpus'tan oluşan pretraining corpus'u; dört kategoriye ayrılır: **web** (Pile-CC, OpenWebText2), **academics** (PubMed, ArXiv, FreeLaw, USPTO), **books** (Books3, Project Gutenberg), **dialog** (Ubuntu IRC, HackerNews, YouTube subtitles, EuroParl).

#### Quality and safety

- **Kalite subjektif:**
    - Birçok LLM Wikipedia'ya, kitaplara, belirli web sitelerine **benzeyen** metni seçmeye çalışır (quality classifier).
    - **Boilerplate** ve **yetişkin içeriği** çıkarmak gerekir.
    - **Deduplication** birçok seviyede: URL, doküman, hatta satır.
- **Güvenlik de subjektif:**
    - **Toxicity detection** ile filtreleme.
    - Ama **lehçelerle** (ör. African American English) yazılmış veriyi yanlışlıkla toxic diye işaretleyebilir → bu toplulukların dili veriden silinir (bias).

#### What does a model learn?

- Metin **çok fazla bilgi** içerir.
- Tüm bu bilgiyi içeren çok sayıda metinle pretraining, LLM'leri güçlü kılan şey.
- İnsanların nasıl iletişim kurduğuna ve cümle kurduğuna dair **daha çok örnek → daha iyi performans**.
- Daha çok veri, daha çok bağlam.

#### Copyright

- Akademik ve kitap kaynaklı edebi veride **telif** sorunları olabilir.
- ABD'de **"fair use"** doktrini dönüştürücü (transformative) kullanıma izin verebilir; ama dünyanın diğer yerlerinde durum farklı olabilir.
- Aynı problem **görüntü üreten** generative AI'da da var (telifli içerikle eğitilmiş modeller).
- Web'den toplanan veride de telif sorunları olabilir.
- **Hâlâ açık bir hukuki soru.**

#### Consent and privacy

- İnsanlar internette çok şeyi **açıkça** paylaşıyor: CV'ler, sosyal medya hesapları, kişisel web siteleri.
- Bunlar **kişisel olarak tanımlanabilir bilgi (PII)** içerebilir.
- Görüntü üretiminde de **rıza (consent)** sorunu var: eserlerini web'de herkese açık paylaşan sanatçılar.
- **Bir şeyin herkese açık paylaşılmış olması, o verinin ML sistemlerini eğitmek için serbestçe kullanılabileceği anlamına gelmez.**

### Finetuning

- LLM'e **belirli bir görev için alan bilgisi** vermek için yapılan adım.
    - Belki LLM'i **finans** alanında kullanmak istiyoruz.
    - Çok dilli bir LM'in **nadir diller** için daha fazla veri görmesi gerekiyor.
    - Orijinal eğitim verisine erişimimiz olmayabilir.
    - Modeli sıfırdan yeniden eğitmek de **çok maliyetli**.
- **Tanım:** pretrained bir modeli alıp, parametrelerinin bir kısmını ya da tamamını **yeni veriye** uyarlamak için eğitime devam etmek.

- **Dört farklı finetuning yolu** var; **hangi parametrelerin güncellendiğine** göre ayrılırlar:

![Dört finetuning türü: continued pretraining, parameter-efficient finetuning (LoRA), MLM finetuning (classification head), instruction tuning (SFT) — J&M Chapter 8](../../../NLP/fig/nlpB_finetuning_types.png)

| Yöntem | Güncellenen | Veri | Objective | Kullanım |
|---|---|---|---|---|
| **Continued pretraining** | Tüm parametreler | Finetuning domain'inden ham metin | Next word prediction | Aynı domain'de |
| **Parameter-efficient finetuning (PEFT, ör. LoRA)** | Sadece yeni/küçük parametreler | Domain verisi | Next word prediction | Aynı domain'de |
| **Finetuning for classification (MLM finetuning)** | Sadece classification head (ya da tümü) | Görevden supervised veri | Görev-özel loss | O görevde |
| **Instruction tuning (SFT)** | Tüm parametreler (ya da PEFT) | Supervised instruction'lar | Next word prediction | **Görülmemiş görevlerde** |

#### Continued pretraining

- Modelin **tüm parametrelerini** yeni veri üzerinde eğit.
- Pretraining ile **aynı yöntem** (word prediction) ve **aynı loss** (cross-entropy).
- Sanki yeni veri pretraining verisinin **kuyruğuna** eklenmiş gibi.

#### Parameter-efficient finetuning (PEFT)

- Tüm parametreleri yeniden eğitmek **yavaş ve pahalı**.
- Bunun yerine parametrelerin bir kısmını **dondur (freeze)**, sadece bir **alt kümesini** eğit.
- Hangi parametrelerin seçildiği önemli — ve hangilerinin faydalı olduğunu anlamak **kolay değil**.

#### LoRA (Low-Rank Adaptation) — Hu et al., 2022

- Bir PEFT yöntemi.
- Transformer'larda çok sayıda **dense matris çarpım katmanı** var ($W^Q, W^K, W^V, W^O$, FFN).
- Finetuning sırasında bu katmanları güncellemek yerine:
    - Bu katmanları **dondur**,
    - Daha az parametreli **low-rank bir yaklaşımı** güncelle.
- $W \in \mathbb{R}^{N \times d}$ güncellenmez; onun yerine $A \in \mathbb{R}^{N \times r}$ ve $B \in \mathbb{R}^{r \times d}$ (ile $r \ll \min(N, d)$) eğitilir:

$$
\mathbf{h} = \mathbf{x}W + \mathbf{x}AB
$$

- Parametre sayısı $N \cdot d$ yerine $r(N + d)$. Örnek: $N = d = 4096$, $r = 8$ → 16.8M yerine 65.5K parametre (~%0.4).
- $r$ küçüktür — LoRA makalesi $r = 1$ veya $2$'nin bile bazı görevlerde yettiğini gösteriyor; pratikte genelde $r = 8$–$64$.
- Eğitim sonrası $W' = W + AB$ ile birleştirilebilir (inference'ta ek gecikme yok); farklı görevler için farklı küçük adapter'lar saklanabilir.

![LoRA reparametrizasyonu: donmuş pretrained W'nin yanına r rank'lı A (Gaussian ile başlatılır) ve B (sıfırla başlatılır) matrisleri ekleniyor; çıktı h iki yolun toplamı.](../../../NLP/fig/nlpB_paper_hu2022_fig1.png)

> Figür: Hu et al. (2022), *LoRA: Low-Rank Adaptation of Large Language Models*, Figure 1 — [arXiv:2106.09685](https://arxiv.org/abs/2106.09685)

- Figürdeki notasyon paper'ınki: $h = W_0 x + BAx$ (column-vector); bizim $\mathbf{x}W + \mathbf{x}AB$ yazımımız aynı şeyin row-vector hâli ($A$ ve $B$'nin rolleri yer değiştiriyor). Önemli detay: $B = 0$ ile başlatıldığı için eğitimin başında $\Delta W = BA = 0$ — model tam olarak pretrained model gibi başlıyor.

PEFT kütüphanesiyle LoRA:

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

> Kaynak: [huggingface/peft — README.md, Quickstart](https://github.com/huggingface/peft/blob/f65931fd144f37ceb796831e6acefd99402a32bb/README.md#L41-L61) — [PEFT docs](https://huggingface.co/docs/peft/index)

- 3 milyar parametrenin sadece **%0.12**'si eğitiliyor — slayttaki "freeze W, update A and B" fikrinin pratiği.

#### Finetuning for classification

- Bir LM'i **sınıflandırıcı** olarak kullan (ör. sentiment classifier).
- En üst katmanın üstüne **ekstra neural devre** (classification head) ekle.
- Bu katman üst katman embedding'lerinin bir kısmını (BERT'te `[CLS]` token'ı) alır ve sınıflandırma çıktısı üretir.
- Genelde **BERT gibi masked LM'lerle**: pretrained modelin tamamı dondurulup sadece classification head yeni veriyle eğitilebilir; pratikte çoğu zaman **tüm model** küçük learning rate'le birlikte fine-tune edilir (daha iyi sonuç verir).

Hugging Face sequence classification guide'ından (DistilBERT, IMDb sentiment):

```py
>>> from transformers import AutoModelForSequenceClassification, TrainingArguments, Trainer

>>> model = AutoModelForSequenceClassification.from_pretrained(
...     "distilbert/distilbert-base-uncased", num_labels=2, id2label=id2label, label2id=label2id
... )
```

```py
>>> training_args = TrainingArguments(
...     output_dir="my_awesome_model",
...     learning_rate=2e-5,
...     per_device_train_batch_size=16,
...     per_device_eval_batch_size=16,
...     num_train_epochs=2,
...     weight_decay=0.01,
...     eval_strategy="epoch",
...     save_strategy="epoch",
...     load_best_model_at_end=True,
...     push_to_hub=True,
... )

>>> trainer = Trainer(
...     model=model,
...     args=training_args,
...     train_dataset=tokenized_imdb["train"],
...     eval_dataset=tokenized_imdb["test"],
...     processing_class=tokenizer,
...     data_collator=data_collator,
...     compute_metrics=compute_metrics,
... )

>>> trainer.train()
```

> Kaynak: [Text classification — Hugging Face Transformers docs](https://huggingface.co/docs/transformers/tasks/sequence_classification) — [huggingface/transformers, docs/source/en/tasks/sequence_classification.md, L147-L187](https://github.com/huggingface/transformers/blob/11bdab8bc2c8cea8bd7d34eb3fdc4e64f969333d/docs/source/en/tasks/sequence_classification.md#L147-L187)

- `AutoModelForSequenceClassification` = pretrained encoder + rastgele başlatılmış classification head. Bu örnekte **tüm** parametreler güncelleniyor; sadece head'i eğitmek için `model.distilbert.requires_grad_(False)` gibi encoder dondurulabilir.

#### Supervised finetuning (SFT)

- Çoğu kişinin zaten kullandığı şey.
- **Instruction finetuning:** pretrained LM'lerin **metin talimatlarını takip etmeyi** öğrenmesi.
- LLM'i **prompt'lar ve istenen cevaplar**dan oluşan bir veri setiyle eğit; her komuta supervised bir cevap.

```python
from trl import SFTTrainer
from datasets import load_dataset

trainer = SFTTrainer(
    model="Qwen/Qwen3-0.6B",
    train_dataset=load_dataset("trl-lib/Capybara", split="train"),
)
trainer.train()
```

> Kaynak: [SFT Trainer — TRL docs](https://huggingface.co/docs/trl/sft_trainer) — [huggingface/trl, docs/source/sft_trainer.md, L17-L26](https://github.com/huggingface/trl/blob/f2b8353877d827aee5d71348a8fd0ab64095db51/docs/source/sft_trainer.md#L17-L26)

### Evaluation of LLMs

#### Perplexity

- Language model'lerde olduğu gibi LLM'leri de **perplexity** ile değerlendiririz.
- Modelin test setine atadığı olasılığın **tersi** (token sayısıyla normalize):

$$
\text{PP}_\theta(w_{1:n}) = P_\theta(w_{1:n})^{-\frac{1}{n}} = \sqrt[n]{\prod_{i=1}^{n} \frac{1}{P_\theta(w_i \mid w_{<i})}}
= \exp\left(-\frac{1}{n} \sum_{i=1}^{n} \log P_\theta(w_i \mid w_{<i})\right)
$$

- Sete daha düşük olasılık → **daha yüksek perplexity**.
- **Perplexity ne kadar düşükse model o kadar iyi** (model olası yeni veriye "şaşırmamalı").
- Perplexity'yi minimize etmek = olasılığı maksimize etmek. Ayrıca $\exp$(ortalama cross-entropy loss) ile aynı.
- İki LLM'i karşılaştırırken **aynı tokenizer**'ı kullandıklarından emin ol — tokenizasyon perplexity'yi etkiler.

Hugging Face perplexity guide'ından (GPT-2, WikiText-2, sliding window):

```python
import torch
from tqdm import tqdm

max_length = model.config.n_positions
stride = 512
seq_len = encodings.input_ids.size(1)

nll_sum = 0.0
n_tokens = 0
prev_end_loc = 0
for begin_loc in tqdm(range(0, seq_len, stride)):
    end_loc = min(begin_loc + max_length, seq_len)
    trg_len = end_loc - prev_end_loc  # may be different from stride on last loop
    input_ids = encodings.input_ids[:, begin_loc:end_loc].to(device)
    target_ids = input_ids.clone()
    target_ids[:, :-trg_len] = -100

    with torch.no_grad():
        outputs = model(input_ids, labels=target_ids)

        # loss is calculated using CrossEntropyLoss which averages over valid labels
        # N.B. the model only calculates loss over trg_len - 1 labels,
        # because it internally shifts the labels to the left by 1.
        neg_log_likelihood = outputs.loss

    # Accumulate the total negative log-likelihood and the total number of tokens
    num_valid_tokens = (target_ids != -100).sum().item()  # number of valid tokens in target_ids
    batch_size = target_ids.size(0)
    # subtract batch_size due to internal label shift
    num_loss_tokens = num_valid_tokens - batch_size
    nll_sum += neg_log_likelihood * num_loss_tokens
    n_tokens += num_loss_tokens

    prev_end_loc = end_loc
    if end_loc == seq_len:
        break

avg_nll = nll_sum / n_tokens  # average negative log-likelihood per token
ppl = torch.exp(avg_nll)
```

> Kaynak: [Perplexity of fixed-length models — Hugging Face Transformers docs](https://huggingface.co/docs/transformers/perplexity) — [huggingface/transformers, docs/source/en/perplexity.md, L103-L142](https://github.com/huggingface/transformers/blob/11bdab8bc2c8cea8bd7d34eb3fdc4e64f969333d/docs/source/en/perplexity.md#L103-L142) (uyarlanmıştır: iki uzun yorum satırı 100 karakter sınırı için bölündü/taşındı; `model`, `encodings`, `device` aynı sayfadaki önceki bloklarda GPT-2-large ve WikiText-2 ile tanımlanıyor)

- Sayfanın sonucu: `stride = 1024` (örtüşme yok) ile PPL 19.44; `stride = 512` sliding window ile **16.44** — model daha çok bağlam görünce daha az şaşırıyor. Ayrıca not: perplexity BERT gibi **masked** LM'ler için iyi tanımlı değil.

#### Other evaluation metrics

- **Size:** büyük modeller çok GPU, eğitim süresi ve saklama belleği ister.
- **Energy usage:** modeller büyüdükçe çevresel etkileri de büyür — sürdürülebilirlik.
- **Fairness:** cinsiyet ve ırk stereotiplerini ölçen benchmark'lar, farklı diller için performans, diğer adalet metrikleri.

### Scalability

- Modeller büyüdükçe **daha çok parametre** → **daha çok hesaplama**.
- Eğitimde **paralel hesaplama** mümkün (teacher forcing sayesinde tüm pozisyonlar aynı anda).
- **Ama inference'ta değil!** Sonraki token'lar **teker teker** üretilir (autoregressive).
- Aynı değerlerin tekrar hesaplanmasını önlemek için **KV cache** kullanılır: önceki token'ların key ve value vektörleri saklanır; yeni token için sadece onun $q, k, v$'si hesaplanıp cache'teki $K, V$ ile attention yapılır.
- Scaling laws (Kaplan et al., 2020): loss, parametre sayısı, veri miktarı ve compute ile **power law** şeklinde azalıyor.

### Harms of LLMs

- **Hallucination:** model akıcı ama **yanlış/uydurma** bilgi üretir (ör. var olmayan mahkeme kararlarına atıf yapan avukat haberleri, sahte kaynakça). Model "doğru" değil "olası" metin üretmek üzere eğitildi.
- **Copyright:** telifli eserlerin eğitimde kullanılması ve model çıktısında ezberlenmiş içeriğin aynen üretilmesi; yazarların ve yayıncıların açtığı davalar.
- **Privacy:** modeller eğitim verisindeki kişisel bilgileri (PII) **ezberleyip** geri üretebilir. Bu büyük bir problem; artık LLM'lerin eğitim verisini **"unutması"** (machine unlearning) üzerine araştırmalar var.
- **Toxicity and abuse:** toxic, nefret içeren, taciz edici çıktılar; zararlı içerik üretmek için kötüye kullanım.
- **Misinformation:** inandırıcı yanlış bilginin ve propagandanın ölçekli üretimi.

### Sık yapılan hatalar / sınav tuzakları

- **Top-k ile $k = 1$ = greedy.** Top-p'de küme boyutu **değişkendir**, top-k'da sabit.
- **Temperature:** $\tau < 1$ dağılımı **sivriltir** (daha greedy), $\tau > 1$ **düzleştirir**; $\tau$ logit'e **softmax'tan önce** uygulanır.
- Pretraining **self-supervised**'dır (label = sonraki kelime), unsupervised değil.
- Cross-entropy one-hot target ile $-\log \hat{y}[\text{doğru kelime}]$'ye indirgenir.
- **Teacher forcing:** eğitimde modelin kendi tahmini değil, **gerçek** geçmiş verilir.
- Perplexity: **düşük = iyi**; farklı tokenizer'lı modeller doğrudan karşılaştırılamaz.
- LoRA'da $W$ **donmuş**; sadece $A$ ve $B$ eğitilir; çıktı $xW + xAB$.
- Eğitim paralel, **inference sıralı** → KV cache.

### Endüstride

- **Inference:** vLLM, TGI, llama.cpp, SGLang (KV cache yönetimi, batching, quantization). API'lerde `temperature`, `top_p`, `top_k` parametreleri doğrudan bu bölümdeki kavramlar.
- **Finetuning:** Hugging Face `transformers` + `peft` (LoRA/QLoRA) + `trl` (SFT/DPO); büyük ölçekte DeepSpeed / FSDP. Çoğu şirket sıfırdan pretraining yapmaz; açık ağırlıklı bir modeli (Llama, Qwen, Mistral) LoRA ile uyarlar.
- **Veri:** FineWeb, RedPajama, Dolma gibi açık pretraining corpus'ları; dedup (MinHash), quality classifier'lar, PII temizleme.
- **Değerlendirme:** perplexity'nin ötesinde görev benchmark'ları (MMLU vb.), `lm-evaluation-harness`, LLM-as-a-judge; üretimde hallucination ve toxicity için guardrail'ler.

### Pratik

- **Soru:** XOR ağında input $[3, 2]$ için çıktı? (ReLU her katmanda)
    - **Cevap:** $h_1 = 5$, $h_2 = 4$, $y = \text{ReLU}(-3) = 0$.
- **Soru:** Olasılıklar [0.5, 0.2, 0.15, 0.1, 0.05] için top-k ($k=2$) ve top-p ($p=0.8$) hangi kelimeleri tutar?
    - **Cevap:** top-2: ilk iki kelime, yeniden normalize [0.714, 0.286]. top-p: kümülatif 0.5, 0.7, 0.85 → ilk **üç** kelime ($\ge 0.8$ olan en küçük küme).
- **Soru:** Logit'ler [2, 1] için $\tau = 1$ ve $\tau = 0.5$'te softmax?
    - **Cevap:** $\tau = 1$: [0.731, 0.269]; $\tau = 0.5$ (logit'ler [4, 2]): [0.881, 0.119] → daha sivri.
- **Soru:** Model doğru kelimeye 0.25 olasılık atadıysa CE loss nedir?
    - **Cevap:** $-\ln 0.25 \approx 1.386$ nat.
- **Soru:** $W$ boyutu $1024 \times 1024$, LoRA rank $r = 4$. Eğitilen parametre sayısı?
    - **Cevap:** $4 \cdot (1024 + 1024) = 8192$ (tam güncellemede 1,048,576).
- **Soru (Tophat):** "Attention is all you need! Geçen hafta neye dikkat ettin?" (Isınma.)

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 7 "Transformers and Pretraining", Chapter 8 "Post-training". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/)
- Radford, A., Wu, J., Child, R., Luan, D., Amodei, D., & Sutskever, I. (2019). Language Models are Unsupervised Multitask Learners. OpenAI technical report (GPT-2; tl;dr summarization).
- Brown, T. et al. (2020). Language Models are Few-Shot Learners. NeurIPS. [arXiv:2005.14165](https://arxiv.org/abs/2005.14165)
- Fan, A., Lewis, M., & Dauphin, Y. (2018). Hierarchical Neural Story Generation. ACL. [ACL Anthology P18-1082](https://aclanthology.org/P18-1082/) (top-k sampling)
- Holtzman, A., Buys, J., Du, L., Forbes, M., & Choi, Y. (2020). The Curious Case of Neural Text Degeneration. ICLR. [arXiv:1904.09751](https://arxiv.org/abs/1904.09751)
- Sutskever, I., Vinyals, O., & Le, Q. V. (2014). Sequence to Sequence Learning with Neural Networks. NeurIPS. [arXiv:1409.3215](https://arxiv.org/abs/1409.3215)
- Bahdanau, D., Cho, K., & Bengio, Y. (2015). Neural Machine Translation by Jointly Learning to Align and Translate. ICLR. [arXiv:1409.0473](https://arxiv.org/abs/1409.0473)
- Raffel, C. et al. (2020). Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer. JMLR. [arXiv:1910.10683](https://arxiv.org/abs/1910.10683) (C4)
- Dodge, J. et al. (2021). Documenting Large Webtext Corpora: A Case Study on the Colossal Clean Crawled Corpus. EMNLP. [arXiv:2104.08758](https://arxiv.org/abs/2104.08758)
- Gao, L. et al. (2020). The Pile: An 800GB Dataset of Diverse Text for Language Modeling. [arXiv:2101.00027](https://arxiv.org/abs/2101.00027)
- Hu, E. J. et al. (2022). LoRA: Low-Rank Adaptation of Large Language Models. ICLR. [arXiv:2106.09685](https://arxiv.org/abs/2106.09685)
- Kaplan, J. et al. (2020). Scaling Laws for Neural Language Models. [arXiv:2001.08361](https://arxiv.org/abs/2001.08361)
- Hugging Face docs: [Generation strategies](https://huggingface.co/docs/transformers/generation_strategies), [Text generation](https://huggingface.co/docs/transformers/llm_tutorial), [Perplexity](https://huggingface.co/docs/transformers/perplexity), [Text classification](https://huggingface.co/docs/transformers/tasks/sequence_classification), [PEFT](https://huggingface.co/docs/peft/index), [TRL SFT Trainer](https://huggingface.co/docs/trl/sft_trainer)
