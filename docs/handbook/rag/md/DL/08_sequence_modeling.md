---
course: DL
course_title: "Deep Learning"
title: "Lecture 8 — Sequence Modeling (RNN, LSTM, GRU)"
language: tr
source: DL/08_sequence_modeling.md
covers:
  - "Sequence nedir, text'i neural network'e nasıl veririz: integer id → one-hot → learned embedding (Word2vec)"
  - "Language modeling task'i, n-gram'lar ve yeni metrikler: perplexity, BLEU, ROUGE, MAUVE, Self-BLEU"
  - "Recurrent neural network (RNN): recurrence formülü, unfolding, many-to-one / one-to-many / many-to-many, image captioning"
  - "RNN training: backpropagation through time (BPTT) türetmesi, vanishing / exploding gradient, gradient clipping"
  - "LSTM: cell state, forget / input / output gate, Constant Error Carousel; peephole varyantı"
  - "GRU: reset ve update gate ile sadeleştirilmiş LSTM"
sections:
  - {line: 45, title: "8.1 Context: sequence nedir?"}
  - {line: 56, title: "8.2 Text'i temsil etmek (Representing text)"}
  - {line: 109, title: "8.3 Word2vec"}
  - {line: 172, title: "8.4 Yeni bir task: language modeling"}
  - {line: 201, title: "8.5 Yeni task, yeni metrikler"}
  - {line: 368, title: "8.6 Sequence uygulamalarının çeşitliliği"}
  - {line: 397, title: "8.7 Recurrent Neural Networks (RNN)"}
  - {line: 510, title: "8.8 Örnekler"}
  - {line: 560, title: "8.9 Multi-layered ve Bi-directional RNN"}
  - {line: 592, title: "8.10 Training: önce backpropagation'ı hatırla"}
  - {line: 611, title: "8.11 Training RNNs: loss ve Backpropagation Through Time (BPTT)"}
  - {line: 803, title: "8.12 LSTM: core concept"}
  - {line: 1009, title: "8.13 GRU (Gated Recurrent Unit)"}
  - {line: 1093, title: "8.14 Summary"}
  - {line: 1104, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 1123, title: "Endüstride"}
  - {line: 1139, title: "Kaynaklar"}
---

## Lecture 8 — Sequence Modeling (RNN, LSTM, GRU)

**Bu bölümde:**

- Sequence nedir, text'i neural network'e nasıl veririz: integer id → one-hot → learned embedding (Word2vec)
- Language modeling task'i, n-gram'lar ve yeni metrikler: perplexity, BLEU, ROUGE, MAUVE, Self-BLEU
- Recurrent neural network (RNN): recurrence formülü, unfolding, many-to-one / one-to-many / many-to-many, image captioning
- RNN training: backpropagation through time (BPTT) türetmesi, vanishing / exploding gradient, gradient clipping
- LSTM: cell state, forget / input / output gate, Constant Error Carousel; peephole varyantı
- GRU: reset ve update gate ile sadeleştirilmiş LSTM

### 8.1 Context: sequence nedir?

- **Sequence**: uzunluğu önceden belli olmayan (arbitrary length) veridir; document'lar, time-series'ler vb.
  - Elemanlar belli bir **sırada** (order) gelir.
  - Elemanlar **birbirine bağımlıdır** (depend on each other).
- Örnekler: text, audio sample'ları, brain wave'ler, radio wave'ler, hava sıcaklığı, borsa endeksi...
- Text, sequence'lerin ana kaynağıdır.
- Bunu şöyle düşün: bir fotoğrafta pikselleri karıştırırsan resim bozulur ama fotoğrafın "boyu" hep aynıdır.
  Bir cümlede ise hem uzunluk değişir (3 kelime de olur 300 de) hem de "köpek adamı ısırdı" ile
  "adam köpeği ısırdı" aynı kelimelerle bambaşka şey söyler. Sıra, bilginin kendisidir.

### 8.2 Text'i temsil etmek (Representing text)

Soru: text'i bir neural network'e verirken nasıl encode ederiz? Network ASCII karakter değil sayı bekler.

#### Idea #0: her kelimeye unique integer id

- "apple" → 1, "orange" → 2, ...
- **Problem #0:** id'ler çok büyük sayılara çıkar. İngilizce vocabulary'si 500.000+ kelime civarındadır.
- **Problem #1:** id'ler arasında anlamlı bir similarity yoktur. Örneğin "water" id=5, "wet" id=17845 olabilir;
  semantically çok yakın olmalarına rağmen sayılar bunu yansıtmaz. Üstelik model 17845'i 5'ten "büyük" sanar.
- Bunu şöyle düşün: sınıftaki öğrencilere okul numarası vermek gibi. 1024 numaralı öğrenci ile 1025 numaralı
  öğrencinin kardeş olduğu anlamına gelmez; numara sadece etiket.

#### Idea #1: one-hot vector

- Her kelime için bir tane 1, geri kalanı 0 olan sabit boyutlu vektör:
  - motel = [0 0 0 0 0 0 0 0 0 0 0 1 0 0]
  - hotel = [0 0 0 0 1 0 0 0 0 0 0 0 0 0]
- **Problem #0:** vektör boyutu = vocabulary'deki kelime sayısı. Vektörler çok uzun olur, memory israfı.
- **Problem #1:** bütün vektörler birbirine **orthogonal**'dır; yine similarity kavramı yok:

$$
\text{motel}^\top \text{hotel} = 0
$$

#### Idea #2: encoding'i öğren (learn the encoding)

- **Distributional semantics:** "a word's meaning is given by the words that frequently appear close-by".
  Modern statistical NLP'nin en başarılı fikirlerinden biri.
- Bir kelime $w$ text'te geçtiğinde, onun **context**'i yakınında (fixed-size window içinde) geçen kelimeler kümesidir.
  - "...government debt problems turning into **banking** crises as happened in 2009..."
  - "...saying that Europe needs unified **banking** regulation to replace the..."
  - "...India has just given its **banking** system a shot in the arm..."
  - "banking"in anlamını etrafındaki kelimeler (debt, crises, regulation, system) verir.
- Bunu şöyle düşün: "Bana arkadaşını söyle, sana kim olduğunu söyleyeyim." Bir kelimeyi hep aynı tür kelimelerin
  yanında görüyorsan, o kelimenin ne demek olduğunu sözlüğe bakmadan tahmin edersin.

#### Word vectors (embeddings)

- Her kelime için **dense** bir vektör kurarız; öyle ki benzer context'lerde geçen kelimelerin vektörleri birbirine benzesin.
- Similarity ölçüsü: vektörlerin dot (scalar) product'ı.
- Bu vektörlere **embedding** denir. Semantically benzer kelimeler embedding space'te birbirine yakın olur
  (banking, monetary, money, pay, euro, yuan, dollar, lira, loan... aynı bölgede kümelenir).

$$
\text{banking} = \begin{bmatrix} 0.286 \\ 0.792 \\ -0.177 \\ -0.107 \\ 0.109 \\ -0.542 \\ 0.349 \end{bmatrix},
\qquad
\text{monetary} = \begin{bmatrix} 0.413 \\ 0.582 \\ -0.007 \\ -0.247 \\ 0.216 \\ -0.718 \\ 0.147 \end{bmatrix}
$$

- Bu iki vektörün dot product'ı $\approx 1.07$ çıkar (pozitif ve büyük → benzer).
  One-hot'ta aynı işlem her zaman 0 veriyordu.

### 8.3 Word2vec

- Word vector öğrenmek için bir framework (Mikolov et al., 2013); bir dönem aşırı popülerdi.
- **Input:** büyük bir text corpus'u (kitaplar, Wikipedia, gazeteler...).
- **Output:** her kelime için (tipik olarak 100–300 boyutlu) bir vektör; semantic ilişkileri encode eder:

$$
\text{vec}(\text{king}) - \text{vec}(\text{man}) + \text{vec}(\text{woman}) \approx \text{vec}(\text{queen})
$$

- **Training:** iki varyant var.

| Varyant | Ne tahmin eder? | Sezgi |
|---|---|---|
| **Continuous Bag of Words (CBOW)** | Etraftaki context kelimelerinden **target** kelimeyi | Boşluk doldurma: "kedi ___ içti" → süt |
| **Skip-Gram** | Target kelimeden etraftaki **context** kelimeleri | Tersi: "süt" → yanında "kedi", "içti" olur |

- **Mechanism:** tek hidden layer'lı **shallow** bir neural network; training corpus'taki co-occurrence'a bakarak
  kelime ilişkilerini öğrenir. Hidden layer'ın weight'leri = embedding tablosu.
- Skip-gram objective'i (slaytta yok, tamamlandı): center word $w_c$, context word $w_o$ için

$$
P(w_o \mid w_c) = \frac{\exp(\mathbf{u}_o^\top \mathbf{v}_c)}{\sum_{w \in V} \exp(\mathbf{u}_w^\top \mathbf{v}_c)},
\qquad
J = -\frac{1}{T}\sum_{t=1}^{T} \sum_{-m \le j \le m,\ j \ne 0} \log P(w_{t+j} \mid w_t)
$$

  - $\mathbf{v}_c$: kelimenin "center" vektörü, $\mathbf{u}_o$: "context" vektörü, $m$: window size, $T$: corpus uzunluğu.
  - Payda bütün vocabulary üzerinden toplam olduğu için pahalıdır; pratikte negative sampling kullanılır.

**Advantages**

- Semantic ve syntactic ilişkileri yakalar (analogy'ler).
- Low-dimensional, dense vektörler downstream NLP task'leri için computationally efficient.
- Pre-trained embedding'ler farklı uygulamalarda tekrar kullanılabilir.

**Limitations**

- **Out-of-vocabulary (OOV)** kelimelerde zorlanır.
- **Polysemy**'yi (çok anlamlılık) hesaba katmaz: "bank" (banka / nehir kıyısı) için tek vektör.
- **Static** embedding: context'e göre değişmez (BERT gibi sonraki modeller değişir).

Yaşına rağmen hâlâ kullanılır: kaynak kısıtlı ortamlarda ya da domain-specific task'lerde, pretrained Word2vec
embedding'leri domain corpus'u üzerinde fine-tune edilir.

- **Bugünkü standart:** bir transformer'ın (BERT, RoBERTa, LLaMA, GPT...) pretrained token embedding'lerini kullanmak
  (Lecture 9). Şimdilik her token'ın embedding'inin elimizde hazır olduğunu varsayıyoruz.

```python
>>> from gensim.test.utils import common_texts
>>> from gensim.models import Word2Vec
>>>
>>> model = Word2Vec(sentences=common_texts, vector_size=100, window=5, min_count=1, workers=4)
>>> model.save("word2vec.model")

>>> vector = model.wv['computer']  # get numpy vector of a word
>>> sims = model.wv.most_similar('computer', topn=10)  # get other similar words
```

> Kaynak: [gensim — models.word2vec modül dokümantasyonu](https://github.com/piskvorky/gensim/blob/37f90ec121eb7cd401448a947e80953e0c53ccdc/gensim/models/word2vec.py#L40-L68) — piskvorky/gensim, `gensim/models/word2vec.py` (docstring; iki parça birleştirildi)

- `sg=1` verirsen Skip-Gram, varsayılan `sg=0` CBOW'dur.

### 8.4 Yeni bir task: language modeling

- **Language modeling:** bir sonraki kelimenin ne olacağını tahmin etme task'i. Her yazı yazdığımızda kullanıyoruz
  (klavye önerileri, arama kutusu "what is the..." tamamlama).
- Formal tanım: bir kelime dizisi $x^{(1)}, x^{(2)}, \dots, x^{(t)}$ verildiğinde, sonraki kelimenin
  probability distribution'ını hesapla:

$$
P\left(x^{(t+1)} \mid x^{(t)}, \dots, x^{(1)}\right), \qquad x^{(t+1)} \in V = \{w_1, \dots, w_{|V|}\}
$$

- Çoğu LLM language modeling ile **pretrain** edilir.

#### n-gram

- **n-gram:** ardışık n kelimelik parça. "the students opened their" için:
  - unigram: "the", "students", "opened", "their"
  - bigram: "the students", "students opened", "opened their"
  - trigram: "the students opened", "students opened their"
  - four-gram: "the students opened their"
- Deep learning öncesi dönemde farklı n-gram'ların ne sıklıkta geçtiğinin istatistiği toplanır,
  sonraki kelime/token bununla tahmin edilirdi:

$$
P(w_t \mid w_{t-n+1}, \dots, w_{t-1}) \approx \frac{\text{count}(w_{t-n+1}, \dots, w_{t-1}, w_t)}{\text{count}(w_{t-n+1}, \dots, w_{t-1})}
$$

- Sorunu: n büyüdükçe sayımlar sparse olur (o diziyi hiç görmemişsindir), n küçük kalınca context kaybolur.

### 8.5 Yeni task, yeni metrikler

LLM evaluation metrikleri kabaca dört aileye ayrılır:

| Aile | Örnek metrikler |
|---|---|
| Accuracy | Perplexity, Cross Entropy Loss |
| Similarity | BLEU, ROUGE, METEOR, BERTScore, MoveScore |
| Human Evaluation | Fluency, Relevance, Coherence |
| Bias & Fairness | Data Bias, Algorithmic Bias, Fairness |

#### Perplexity (PPL)

- $N$ token'lık bir reference dizisi $w_1, \dots, w_N$ için:

$$
\text{PPL} = \exp\left(-\frac{1}{N}\sum_{i=1}^{N} \log P(w_i \mid w_1, \dots, w_{i-1})\right)
$$

- Reference cevap "the cat sleeps" olsun; model belki "the dog sleeps" üretti. PPL, modelin **reference cevaptaki**
  token'lara verdiği conditional probability'ler üzerinden hesaplanır (modelin ürettiği kelimeler üzerinden değil).
  Unutma: model her pozisyonda bütün token-space üzerinde bir probability distribution veriyor.
- PPL modelin **uncertainty**'sini ölçer; düşük değer = daha iyi.
- Sezgi: PPL = "model her adımda ortalama kaç seçenek arasında kararsız kalıyor". PPL = 1 → her kelimeden %100 emin.
  PPL = $|V|$ → uniform tahmin, hiçbir şey öğrenmemiş. PPL aslında cross-entropy loss'un $\exp$'idir.

**Örnek** (reference: "the cat sleeps")

| Token | Model probability | $\ln P$ |
|---|---|---|
| $P(\text{the} \mid \langle s \rangle)$ | 0.5 | $-0.6931$ |
| $P(\text{cat} \mid \text{the})$ | 0.4 | $-0.9163$ |
| $P(\text{sleeps} \mid \text{the, cat})$ | 0.3 | $-1.2040$ |

- Log sum $= -2.8134$
- Average $= -2.8134 / 3 = -0.9378$, işaretini çevir: $0.9378$
- Exponentiate: $\text{PPL} = e^{0.9378} \approx 2.55$
- Kontrol: $\text{PPL} = (0.5 \cdot 0.4 \cdot 0.3)^{-1/3} = 0.06^{-1/3} \approx 2.55$. Yani PPL, olasılıkların
  geometric mean'inin tersidir.

#### BLEU (Bilingual Evaluation Understudy)

- Machine-generated text ile reference text arasındaki benzerliği ölçer; esas olarak **machine translation** için.
- Üretilen text'teki n-gram'ların reference'a göre **precision**'ını hesaplar. Aşırı kısa çıktıları cezalandırmak için
  **brevity penalty** içerir. Skor 0–1 (ya da 0–100) arasında; yüksek = reference ile daha uyumlu.
  (Papineni et al., 2002)

$$
\text{BLEU} = \text{BP} \cdot \exp\left(\sum_{n=1}^{N} w_n \log p_n\right)
$$

- $\text{BP}$: brevity penalty
- $w_n$: her n-gram order'ının ağırlığı (genelde uniform, $w_n = 1/N$)
- $p_n$: n-gram'lar için **modified precision**
- $N$: maximum n-gram order (tipik olarak 4)

$$
p_n = \frac{\sum_{\text{n-gram} \in \text{candidate}} \text{Clip}(\text{Count}(\text{n-gram}))}{\sum_{\text{n-gram} \in \text{candidate}} \text{Count}(\text{n-gram})},
\qquad
\text{BP} = \begin{cases} 1 & c > r \\ \exp\left(1 - \dfrac{r}{c}\right) & c \le r \end{cases}
$$

- $c$: candidate uzunluğu (kelime), $r$: reference uzunluğu (birden fazla reference varsa en yakın uzunluk ya da
  effective reference length).

**Adım adım örnek**

- Candidate: "The cat sleeps on mat" (5 kelime)
- Reference: "The cat is sleeping on the mat" (7 kelime)
- $N = 4$, uniform weights: $w_n = 0.25$

1. **Tokenize**
   - Candidate: "The", "cat", "sleeps", "on", "mat"
   - Reference: "The", "cat", "is", "sleeping", "on", "the", "mat"
2. **Her n-gram order için modified precision**
   - n-gram'ları say: candidate'taki bütün n-gram'ları çıkar.
   - Count'u clip et: candidate'ta kaç kez geçtiğini say ama herhangi tek bir reference'ta geçtiği maksimum sayıyla sınırla.
     (Bu olmasa "the the the the" diye çıktı veren model unigram precision'da 1 alırdı.)
   - Precision: toplam clipped count / candidate'taki toplam n-gram sayısı.

**Order 1 (unigram)** — karşılaştırma case-insensitive, yani reference'ta "the" 2 kez var.

| Candidate unigram | Candidate count | Reference count | Clipped |
|---|---|---|---|
| The | 1 | 2 | $\min(1,2)=1$ |
| cat | 1 | 1 | 1 |
| sleeps | 1 | 0 ("sleeps" $\ne$ "sleeping") | 0 |
| on | 1 | 1 | 1 |
| mat | 1 | 1 | 1 |

$$
p_1 = \frac{4}{5} = 0.8
$$

**Order 2 (bigram)** — candidate bigram'ları: "The cat", "cat sleeps", "sleeps on", "on mat" (4 tane).
Reference bigram'ları: "The cat", "cat is", "is sleeping", "sleeping on", "on the", "the mat".

- Sadece "The cat" eşleşir → clipped count = 1.

$$
p_2 = \frac{1}{4} = 0.25
$$

**Order 3 (trigram)** — candidate trigram'ları: "The cat sleeps", "cat sleeps on", "sleeps on mat" (3 tane).
Hiçbiri reference'ta yok → clipped count = 0.

$$
p_3 = \frac{0}{3} = 0, \qquad p_4 = 0
$$

3. **Brevity penalty:** $c = 5$, $r = 7$ → $\text{BP} = \exp(1 - 7/5) = e^{-0.4} \approx 0.6703$
4. **Precision'ları ağırlıklarla birleştir**
   - Dikkat: $p_3 = p_4 = 0$ olduğu için $\log 0 = -\infty$ ve tanım gereği **BLEU = 0** çıkar.
   - Slayttaki $\approx 4.47 \times 10^{-6}$ (0–100'e ölçeklenince $\approx 0.000447$) değeri, sıfır precision'ların
     çok küçük bir $\varepsilon$ ($\approx 10^{-10}$) ile değiştirilmesinden (smoothing) geliyor:

$$
\text{BLEU} = 0.6703 \cdot \exp\left(0.25\,[\ln 0.8 + \ln 0.25 + 2\ln 10^{-10}]\right) \approx 0.6703 \cdot 6.67\times10^{-6} \approx 4.47\times10^{-6}
$$

- Neden bu kadar düşük? Trigram ve 4-gram precision'ları sıfır olduğu için. BLEU mismatch'lere **çok hassastır**.
  Token'ların genelde **subword** olmasının sebebi de bu: "sleep" + "ing" diye bölünseydi "sleeps"/"sleeping"
  kısmen eşleşirdi.

```python
>>> hypothesis1 = ['It', 'is', 'a', 'guide', 'to', 'action', 'which',
...               'ensures', 'that', 'the', 'military', 'always',
...               'obeys', 'the', 'commands', 'of', 'the', 'party']

>>> hypothesis2 = ['It', 'is', 'to', 'insure', 'the', 'troops',
...               'forever', 'hearing', 'the', 'activity', 'guidebook',
...               'that', 'party', 'direct']

>>> reference1 = ['It', 'is', 'a', 'guide', 'to', 'action', 'that',
...               'ensures', 'that', 'the', 'military', 'will', 'forever',
...               'heed', 'Party', 'commands']

>>> reference2 = ['It', 'is', 'the', 'guiding', 'principle', 'which',
...               'guarantees', 'the', 'military', 'forces', 'always',
...               'being', 'under', 'the', 'command', 'of', 'the',
...               'Party']

>>> reference3 = ['It', 'is', 'the', 'practical', 'guide', 'for', 'the',
...               'army', 'always', 'to', 'heed', 'the', 'directions',
...               'of', 'the', 'party']

>>> sentence_bleu([reference1, reference2, reference3], hypothesis1) # doctest: +ELLIPSIS
0.5045...

>>> round(sentence_bleu([reference1, reference2, reference3], hypothesis2),4) # doctest: +ELLIPSIS
0.0
```

> Kaynak: [NLTK — nltk.translate.bleu_score.sentence_bleu](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/translate/bleu_score.py#L59-L91) — nltk/nltk, `nltk/translate/bleu_score.py` (docstring; aradaki açıklama paragrafı çıkarıldı)

- NLTK docstring'i de aynı şeyi söylüyor: herhangi bir n-gram order'ında overlap yoksa BLEU 0 döner; bunu yumuşatmak
  için `SmoothingFunction` verilir.

#### ROUGE, MAUVE, Self-BLEU

- **ROUGE:** BLEU gibi machine-generated text ile reference text benzerliğini ölçer; esas olarak **summarization** için.
  BLEU precision-odaklıyken ROUGE **recall**-odaklıdır (reference'taki n-gram'ların ne kadarı çıktıda var).
- **MAUVE:** üretilen text'in **dağılımı** ile hedef dağılım (ör. insan yazımı text) arasındaki benzerliği ölçer;
  modelin çıktılarının insan-benzeri text'le ne kadar örtüştüğüne bakar.
- **Self-BLEU:** aynı prompt için birden fazla çıktı üret, çıktı çiftleri arasında BLEU hesapla. Düşük Self-BLEU =
  yüksek **diversity** (creative task'lerde iyi). Reference gerektirmez.

### 8.6 Sequence uygulamalarının çeşitliliği

![Sequence task tipleri: one-to-many, many-to-one, many-to-many](../../../DL/fig/l08_p022_2.png)

| Yapı | Örnek | Input → Output |
|---|---|---|
| one-to-one | Vanilla neural network | sabit input → sabit output |
| one-to-many | Image captioning | image → kelime dizisi |
| many-to-one | Sentiment classification | kelime dizisi → sentiment |
| many-to-many (encoder–decoder) | Machine translation | kelime dizisi → kelime dizisi |
| many-to-many (aligned) | Frame-level video classification | her frame → bir label |

#### Neden MLP / CNN kullanamıyorum?

- CNN'ler input ve output'u **değişken uzunlukta** olan task'ler için yetersiz. Video captioning örneği: input'ta
  frame sayısı değişir (10 dakikalık video vs 10 saatlik video), output caption'ı da değişken uzunlukta. CNN sabit
  width/height'lı input alır, farklı boyutlara genelleyemez.
- **Kelimelerin sırası önemlidir.** Bu çoğu sequential veri için doğru. Fully connected network sırayı ayırt etmez,
  bilgi kaçırabilir.
- **Geçmişi hatırlamazlar**; özellikle uzak geçmişi (long-term dependency).

#### Text'in özel durumu

- Sinyaller zaman içindeki amplitude'larıyla temsil edilebilir. Text'te ise sayısal temsil gerekir.
- Şimdilik varsayım: her kelimeye deterministik olarak unique integer ID atanır ("apple" → 1, "orange" → 2...).
  - "I am happy to have enrolled in CS415" → (`<sos>`, 78, 57, 99, 42, 101, 88, 543, 7, 999, `<eos>`)
  - Out-of-vocabulary kelimelere özel bir değer verilebilir (ör. 999).
  - `<sos>` = start of sequence, `<eos>` = end of sequence token'ları.

### 8.7 Recurrent Neural Networks (RNN)

- **Feed-forward network:** $x \to h \to \hat{y}$; bilgi tek yönde akar.
- **Recurrent network:** hidden layer'ın çıktısı bir sonraki adımda kendine geri beslenir (döngü).
- Bir vektör dizisi $x$'i, her time step'te bir **recurrence formula** uygulayarak işleriz:

$$
h_t = f_W(h_{t-1}, x_t)
$$

- $h_t$: new state, $h_{t-1}$: old state, $x_t$: o time step'teki input vektörü, $f_W$: parametreleri $W$ olan fonksiyon.
- Output: $y_t = f_{W_{hy}}(h_t)$ — önceki hidden state'e ve input'a (dolaylı olarak) bağlı.
- **Önemli:** her time step'te **aynı fonksiyon ve aynı parametre seti** kullanılır.
- Bunu şöyle düşün: bir kitap okurken her cümlede beynini sıfırlamıyorsun; kafanda bir "özet" ($h$) tutuyorsun.
  Yeni cümle ($x_t$) gelince eski özeti ($h_{t-1}$) güncelleyip yeni özet ($h_t$) yapıyorsun. Okuma kuralın
  (parametreler) sayfa 1'de de sayfa 300'de de aynı.

#### Unfolded (açılmış) görünüm

![RNN'in zaman içinde açılmış hâli](../../../DL/fig/l08_p027_2.png)

- Unfold edildiğinde RNN, **weight'leri paylaşılan (shared weights) derin bir feedforward network**'tür.
  - Her adım önceki hidden state'i kullandığı için geçmiş input'lar hakkında bilgi taşır (memory'si vardır).
  - Weight'ler "layer"lar (time step'ler) arasında paylaşıldığı için toplam parametre sayısı görece küçüktür
    ve sequence uzunluğundan bağımsızdır.

#### Vanilla RNN cell

Üç grup bağlantıyı parametrize ederiz:

- input-hidden: $W_{xh}$
- hidden-hidden: $W_{hh}$
- hidden-output: $W_{hy}$

$$
h_t = \tanh\left(W_{hh} h_{t-1} + W_{xh} x_t + b_h\right), \qquad y_t = W_{hy} h_t + b_y
$$

- Slayttaki örnek activation olarak ReLU kullanıyor: $y_t = W_{hy}\,\text{ReLU}(W_{hh} h_{t-1} + W_{xh} x_t)$.
  Pratikte default $\tanh$'tır (çıktıyı $[-1, 1]$'e sıkıştırır, state patlamaz).

**Sayısal örnek** (credits: Tom Yeh)

- Input sequence: $3, 4, 5, 6$; activation: ReLU; initial hidden state $h_0 = [0, 0]^\top$
- Parametreler:

$$
W_{hh} = \begin{bmatrix} 1 & -1 \\ 1 & 1 \end{bmatrix}, \quad
W_{hy} = \begin{bmatrix} -1 & 1 \end{bmatrix}, \quad
W_{xh} = \begin{bmatrix} 1 \\ 2 \end{bmatrix}
$$

| $t$ | $x_t$ | $W_{hh} h_{t-1}$ | $W_{xh} x_t$ | Toplam | $h_t = \text{ReLU}(\cdot)$ | $y_t = W_{hy} h_t$ |
|---|---|---|---|---|---|---|
| 1 | 3 | $[0, 0]$ | $[3, 6]$ | $[3, 6]$ | $[3, 6]$ | $-3 + 6 = 3$ |
| 2 | 4 | $[3-6,\ 3+6] = [-3, 9]$ | $[4, 8]$ | $[1, 17]$ | $[1, 17]$ | $-1 + 17 = 16$ |
| 3 | 5 | $[1-17,\ 1+17] = [-16, 18]$ | $[5, 10]$ | $[-11, 28]$ | $[0, 28]$ | $0 + 28 = 28$ |
| 4 | 6 | $[0-28,\ 0+28] = [-28, 28]$ | $[6, 12]$ | $[-22, 40]$ | $[0, 40]$ | $0 + 40 = 40$ |

- Output dizisi: $3, 16, 28, 40$. Dikkat et: aynı $W$'ler dört adımda da kullanıldı; değişen sadece $h$.

PyTorch'un `nn.RNN` dokümantasyonu, modülün yaptığı işi şu "efficient olmayan ama okunabilir" kodla anlatır:

```python
        def forward(x, hx=None, batch_first=False):
            if batch_first:
                x = x.transpose(0, 1)
            seq_len, batch_size, _ = x.size()
            if hx is None:
                hx = torch.zeros(rnn.num_layers, batch_size, rnn.hidden_size)
            h_t_minus_1 = hx
            output = []
            for t in range(seq_len):
                h_t = []
                for layer in range(rnn.num_layers):
                    input_t = x[t] if layer == 0 else h_t[layer - 1]
                    h_t.append(torch.tanh(
                        input_t @ params[f"weight_ih_l{layer}"].T
                        + h_t_minus_1[layer] @ params[f"weight_hh_l{layer}"].T
                        + params[f"bias_hh_l{layer}"]
                        + params[f"bias_ih_l{layer}"]
                    ))
                output.append(h_t[-1])
                h_t_minus_1 = h_t
            output = torch.stack(output)
            h_t = torch.stack(h_t)
            if batch_first:
                output = output.transpose(0, 1)
            return output, h_t
```

> Kaynak: [PyTorch — torch.nn.RNN](https://github.com/pytorch/pytorch/blob/89920e2fd72ab4d0a24ae142bd122d6b4f120be4/torch/nn/modules/rnn.py#L506-L530) — pytorch/pytorch, `torch/nn/modules/rnn.py` (docstring; yayımlanmış hâli: [docs.pytorch.org](https://docs.pytorch.org/docs/stable/generated/torch.nn.RNN.html))

- Dış döngü time step'ler, iç döngü stacked layer'lar. `weight_ih` bizim $W_{xh}$, `weight_hh` bizim $W_{hh}$.

#### Computational graph bakışı

- **Many-to-many:** her time step'te bir $y_t$ ve bir loss $L_t$ üretilir; toplam loss $L = \sum_t L_t$.
  Aynı $W$ bütün $f_W$ node'larına girer.
- **Many-to-one:** sadece son hidden state $h_T$'den tek bir $y$ üretilir. $h_T$'nin **bütün sequence'in context'ini**
  temsil ettiği varsayılır.
- **One-to-many:** tek bir $x$ girer, $h_0 \to h_1 \to \dots$ boyunca her adımda bir $y_t$ çıkar.

#### RNN'lerin sınırı

![Kısa ve uzun vadeli bağımlılıklar](../../../DL/fig/l08_p033_2.png)

- Kısa ve orta vadeli (short-/mid-term) dependency'ler öğrenilebilir.
- Ama model genelde **long-term dependency**'leri öğrenmekte başarısız olur: **vanishing gradient!**
- Sequence uzunlukları tipik olarak 1000'ler mertebesinde olabilir.
- Örnek: "I grew up in France ... (200 kelime) ... I speak fluent ___" → "French" demek için 200 adım geriye
  bakman lazım.

### 8.8 Örnekler

#### Sentiment classification (many-to-one)

- Bir restoran yorumunu ya da IMDB film yorumunu positive / negative olarak sınıfla.
- **Input:** birden fazla kelime, bir ya da daha fazla cümle. **Output:** Positive / Negative.
  - "The food was really good"
  - "The chicken crossed the road because it was uncooked"
- **Yaklaşım 1:** kelimeleri sırayla RNN'e ver ("The" → $h_1$, "food" → $h_2$, ..., "good" → $h_n$); ara output'ları
  **ignore** et, sadece son $h_n$'i bir **linear classifier**'a ver. $h_n$'in bütün cümlenin context'ini taşıdığı varsayılır.
- **Yaklaşım 2 (geçmiş hidden state'leri daha açık hesaba kat):** bütün hidden state'leri topla / ortala,
  $h = \text{Sum}(h_1, \dots, h_n)$, classifier'a bunu ver. Böylece cümlenin başındaki bilgi sona kadar taşınmak zorunda kalmaz.

#### Image captioning (one-to-many)

![Image captioning: CNN + RNN](../../../DL/fig/l08_p037_1.png)

- İlgili çalışmalar: Mao et al. (Multimodal RNN), Karpathy & Fei-Fei (Deep Visual-Semantic Alignments),
  Vinyals et al. (Show and Tell), Donahue et al. (LRCN), Chen & Zitnick.
- Mimari: **Convolutional Neural Network** (image'ı encode eder) + **Recurrent Neural Network** (kelimeleri üretir).
- Adımlar:
  1. Test image'ı bir CNN'den (ör. VGG: conv-64 ... conv-512, FC-4096) geçir.
  2. Image'ı sınıflandırmakla ilgilenmiyoruz; o yüzden **son layer'lar (FC-1000, softmax) atılır**.
  3. Kalan FC-4096 çıktısı $v$, bütün image'ın context'ini temsil ettiği varsayılan vektördür.
  4. RNN'in recurrence'ına image bilgisini ekle:

$$
\text{before: } h = \tanh(W_{xh} x + W_{hh} h), \qquad
\text{now: } h = \tanh(W_{xh} x + W_{hh} h + W_{ih} v)
$$

  5. İlk input `<START>` token'ı. $y_0$ vocabulary üzerinde bir distribution; ondan **sample** al ("straw").
  6. Sample'lanan kelimeyi bir sonraki adımın input'u yap → $y_1$'den sample al ("hat") → ...
  7. `<END>` token'ı sample'lanınca **bitir**.
- **Başarılar:** "A cat sitting on a suitcase on the floor", "Two people walking on the beach with surfboards",
  "A tennis player in action on the court" gibi doğru caption'lar.
- **Başarısızlıklar:** "A woman is holding a cat in her hand" (aslında kürk), "A bird is perched on a tree branch"
  (kuş yok), "A person holding a computer mouse on a desk" (telefon). Model training set'te sık gördüğü kalıpları
  uyduruyor.

#### Machine translation (many-to-many)

- İngilizce → Fransızca: "What is your name" → "Comment tu t'appelles".
- Her input kelimesi için hemen bir output kelimesi üretebilir miyiz ($E_1 \to F_1$, $E_2 \to F_2$...)?
  **Hayır**: cümleler farklı uzunlukta olabilir ve kelimeler hizalanmayabilir. Modelin çevirmeden önce
  **bütün cümleyi görmesi** gerekir.
- Çözüm: önce bütün input'u oku ($E_1, E_2, E_3$ → encoder), sonra output'u üret ($F_1, \dots, F_4$ → decoder).
  Bu **sequence-to-sequence** (Sutskever et al., 2014) yapısıdır; Bahdanau et al. (2014) buna attention ekledi.
- Input-output yapısı eldeki problemin yapısına bağlıdır; RNN'ler de CNN'ler gibi çok çeşitlidir.

### 8.9 Multi-layered ve Bi-directional RNN

![Multi-layer (stacked) RNN](../../../DL/fig/l08_p049_1.png)

- **Multi-layered RNN:** birden fazla hidden layer üst üste konur; alt layer'ın $h_t$'si üst layer'ın input'u olur.
  Representation capacity artar, bedeli: training zorlaşır.
- Neden burada duralım? Layer'lar arası, zaman boyunca skip connection'lar da eklenebilir.

![Bi-directional RNN](../../../DL/fig/l08_p050_1.png)

- **Bi-directional RNN:** input sequence'i hem ileri hem geri yönde işler.
  - "I'm going to a **bank** to deposit some money" vs "I'm going to a **bank** to sit down": "bank"in anlamı
    kendisinden **sonra** gelen kelimelere bağlı.
  - İki unidirectional RNN'in birleşimi: biri baştan sona, diğeri sondan başa.
  - Forward ve backward hidden state'ler **concatenate** edilir: $h_t = [\overrightarrow{h_t}; \overleftarrow{h_t}]$.
  - Modeli geçmiş ve şimdiyle sınırlamaz, "gelecek" context'i de görür.
  - Dikkat: language modeling / generation'da kullanılamaz (gelecek kelimeyi görmek kopya olur); classification,
    tagging gibi bütün cümlenin elde olduğu task'ler içindir.

```python
>>> rnn = nn.LSTM(10, 20, 2)
>>> input = torch.randn(5, 3, 10)
>>> h0 = torch.randn(2, 3, 20)
>>> c0 = torch.randn(2, 3, 20)
>>> output, (hn, cn) = rnn(input, (h0, c0))
```

> Kaynak: [PyTorch — torch.nn.LSTM](https://github.com/pytorch/pytorch/blob/89920e2fd72ab4d0a24ae142bd122d6b4f120be4/torch/nn/modules/rnn.py#L984-L990) — pytorch/pytorch, `torch/nn/modules/rnn.py` (docstring; yayımlanmış hâli: [docs.pytorch.org](https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTM.html))

- `nn.LSTM(10, 20, 2)`: input_size=10, hidden_size=20, num_layers=2 (stacked). `bidirectional=True` verirsen
  output'un son boyutu $2 \times 20$ olur. `nn.RNN` ve `nn.GRU` aynı arayüze sahiptir (sadece `c0` yoktur).

### 8.10 Training: önce backpropagation'ı hatırla

- Tek layer: $y = f(x; W)$, $C = \text{Loss}(y, y_{GT})$. SGD update ve chain rule:

$$
W \leftarrow W - \eta \frac{\partial C}{\partial W}, \qquad
\frac{\partial C}{\partial W} = \left(\frac{\partial C}{\partial y}\right)\left(\frac{\partial y}{\partial W}\right)
$$

- İki layer: $y_1 = f_1(x; W_1)$, $y_2 = f_2(y_1; W_2)$, $C = \text{Loss}(y_2, y_{GT})$:

$$
\frac{\partial C}{\partial W_2} = \left(\frac{\partial C}{\partial y_2}\right)\left(\frac{\partial y_2}{\partial W_2}\right),
\qquad
\frac{\partial C}{\partial W_1} = \left(\frac{\partial C}{\partial y_2}\right)\left(\frac{\partial y_2}{\partial y_1}\right)\left(\frac{\partial y_1}{\partial W_1}\right)
$$

- Layer sayısı arttıkça zincire yeni çarpanlar eklenir. RNN'de "layer sayısı" = sequence uzunluğu.

### 8.11 Training RNNs: loss ve Backpropagation Through Time (BPTT)

#### RNN loss

- Language model olarak eğitirken: her time step'te model vocabulary üzerinde bir distribution verir; biz **beklenen
  (expected)** kelimenin olasılığını maksimize etmek isteriz.
- Toplam loss = her time step'teki loss'ların toplamı (negative log-likelihood / cross-entropy):

$$
L = -\sum_{t=1}^{T} \log P_\theta\left(w_t^{\text{expected}} \mid w_1, \dots, w_{t-1}\right)
$$

- Slayttaki örnek: `<START>` The gray fluffy cat meowed very loudly `<END>` cümlesi için model sırasıyla
  0.2, 0.12, 0.2, 0.19, 0.3, 0.2, 0.2, 0.3 olasılık veriyor; loss $= -(\log 0.2 + \log 0.12 + \dots)$.
  Model her adımda en yüksek olasılığı başka kelimeye vermiş olabilir ("black", "dog"); loss sadece doğru kelimenin
  olasılığına bakar.

#### BPTT türetmesi (Dive into Deep Learning notasyonu)

Genel bir RNN yaz:

$$
h_t = f(x_t, h_{t-1}, w_h), \qquad o_t = g(h_t, w_o)
$$

Loss (T adım üzerinden ortalama):

$$
L = \frac{1}{T}\sum_{t=1}^{T} l(y_t, o_t)
$$

**Adım 1 — kolay kısım.** $w_h$'ye göre türev, chain rule ile:

$$
\frac{\partial L}{\partial w_h}
= \frac{1}{T}\sum_{t=1}^{T} \frac{\partial l(y_t, o_t)}{\partial w_h}
= \frac{1}{T}\sum_{t=1}^{T} \frac{\partial l(y_t, o_t)}{\partial o_t}\,\frac{\partial g(h_t, w_o)}{\partial h_t}\,\frac{\partial h_t}{\partial w_h}
$$

- İlk iki çarpan kolay: loss'un output'a türevi ve output'un hidden state'e türevi.

**Adım 2 — zor kısım: $\partial h_t / \partial w_h$.** Kolay değil, çünkü $h_t$ hem $h_{t-1}$'e hem $w_h$'ye bağlı,
ve $h_{t-1}$ de $w_h$'ye bağlı. Total derivative:

$$
\frac{\partial h_t}{\partial w_h}
= \frac{\partial f(x_t, h_{t-1}, w_h)}{\partial w_h}
+ \frac{\partial f(x_t, h_{t-1}, w_h)}{\partial h_{t-1}}\,\frac{\partial h_{t-1}}{\partial w_h}
$$

- İlk terim: $w_h$'nin bu adıma **doğrudan** etkisi. İkinci terim: $w_h$'nin **önceki adım üzerinden dolaylı** etkisi.

**Adım 3 — recursion'ı aç.** Şu kalıba dikkat: $a_t = b_t + c_t a_{t-1}$ ve $a_0 = 0$ ise

$$
a_t = b_t + \sum_{i=1}^{t-1}\left(\prod_{j=i+1}^{t} c_j\right) b_i
$$

Burada $a_t = \partial h_t/\partial w_h$, $b_t = \partial f(x_t, h_{t-1}, w_h)/\partial w_h$,
$c_t = \partial f(x_t, h_{t-1}, w_h)/\partial h_{t-1}$ koyarsak:

$$
\frac{\partial h_t}{\partial w_h}
= \frac{\partial f(x_t, h_{t-1}, w_h)}{\partial w_h}
+ \sum_{i=1}^{t-1}\left(\prod_{j=i+1}^{t} \frac{\partial f(x_j, h_{j-1}, w_h)}{\partial h_{j-1}}\right)\frac{\partial f(x_i, h_{i-1}, w_h)}{\partial w_h}
$$

- Parantez içindeki $\prod$: **sequence uzunluğuna bağlı uzun bir çarpım**. Bütün dert burada.
- Küçük doğrulama ($t = 2$): $a_2 = b_2 + c_2 a_1 = b_2 + c_2 b_1$. Formül de $b_2 + (c_2) b_1$ verir.

**Adım 4 — vanilla RNN'e uygula.** $h_t = \tanh(W_{hh} h_{t-1} + W_{xh} x_t)$ için bir adımın Jacobian'ı:

$$
\frac{\partial h_t}{\partial h_{t-1}} = \text{diag}\left(1 - h_t^2\right) W_{hh}
$$

Dolayısıyla $k$ adım geriye giden gradient:

$$
\frac{\partial h_t}{\partial h_{t-k}} = \prod_{j=t-k+1}^{t} \text{diag}\left(1 - h_j^2\right) W_{hh}
$$

- Aynı $W_{hh}$ matrisi $k$ kez çarpılıyor (ve araya $\tanh'$ giriyor, ki o da $\le 1$).

![RNN'de gradient akışı: her adımda aynı W ile çarpım](../../../DL/fig/l08_p056_1.png)

- **Gradient flow:** $h_0$'ın gradient'ını hesaplamak $W$'nin birçok çarpanını (ve tekrarlanan $\tanh$) içerir.
- $k$ tane reel sayının çarpımı nasıl sıfıra küçülebilir ya da sonsuza patlayabilirse, matris çarpımı da öyle:
  $0.9^{100} \approx 2.7 \times 10^{-5}$, $1.1^{100} \approx 13781$.

#### Vanishing / exploding gradient koşulları

- RNN gradient'ı, forward computation'daki her adıma karşılık gelen **Jacobian** matrislerinin çarpımıdır
  (Jacobian: vector-valued bir fonksiyonun birinci mertebe kısmi türevler matrisi).
- $\lambda$ = $W_{hh}$'nin en büyük singular value'su, $\gamma$ = activation türevinin üst sınırı olsun
  ($\tanh$ için $\gamma = 1$, sigmoid için $\gamma = 1/4$). Pascanu et al. (2013):
  - $\lambda < 1/\gamma$ olması vanishing gradient için **yeterlidir** (sufficient).
  - $\lambda > 1/\gamma$ olması exploding gradient için **gereklidir** (necessary).
- Gerekçe: $\left\|\text{diag}(\sigma'(\cdot))\,W_{hh}\right\| \le \gamma\lambda$; bu $< 1$ ise $k$ adımda $(\gamma\lambda)^k \to 0$.
- Özet: exploding/vanishing gradient, gradient içinde **aynı çarpanın tekrar tekrar çarpılmasından** kaynaklanır.
- Bunu şöyle düşün: kulaktan kulağa oyunu. Her kişi mesajın %90'ını doğru aktarırsa 50 kişi sonra elinde bir şey
  kalmaz (vanishing). Her kişi biraz abartırsa 50 kişi sonra "komşunun kedisi kayboldu" haberi "şehirde aslan var"a
  döner (exploding).

#### Sorunlarla başa çıkma yolları

(Pascanu et al., 2013; Bengio et al., 2013; Gal & Ghahramani, 2016; Morishita et al., 2017)

| Teknik | Neye yarar |
|---|---|
| Mini-batch creation stratejileri | Benzer uzunluktaki sequence'leri aynı batch'e koy (padding israfı azalır) |
| **Gradient clipping** | Exploding gradient'ı önler |
| Leaky integration | Long-term dependency'leri taşır |
| Momentum | Ucuz "2nd order" etkisi |
| Dropout | Overfitting'i önler |
| Initialization | Doğru aralıkta başlamak exploding/vanishing'i azaltır |
| Sparse gradients | Symmetry breaking |
| Gradient propagation regularizer | Vanishing gradient'ı önler |
| **Gated self-loops (LSTM & GRU)** | Vanishing gradient'ı azaltır |

#### Gradient clipping

![Gradient clipping: clipping'siz ve clipping'li optimizasyon yolu](../../../DL/fig/l08_p059_1.png)

- **Exploding gradient** (largest singular value > 1) için: gradient'ın **norm**'u çok büyükse ölçekle.

$$
\mathbf{g} \leftarrow \begin{cases} \dfrac{\tau}{\|\mathbf{g}\|}\,\mathbf{g} & \|\mathbf{g}\| > \tau \\ \mathbf{g} & \text{aksi halde} \end{cases}
$$

- $\mathbf{g}$: gradient vektörü, $\tau$: threshold. Yön aynı kalır, sadece boy kısalır.
- Loss yüzeyinde "uçurum" (cliff) varsa clipping'siz adım seni çok uzağa fırlatır; clipping'le küçük adımlarla inersin.
- Slayttaki pseudo-code `grad_norm = np.sum(grad * grad)` yazıyor; bu norm'un **karesi**dir. Doğrusu karekökünü
  almaktır: `grad_norm = np.sqrt(np.sum(grad * grad))`.

PyTorch'un resmî word-level language model örneğinde training loop'u (BPTT + clipping bir arada):

```python
def train():
    # Turn on training mode which enables dropout.
    model.train()
    total_loss = 0.
    start_time = time.time()
    ntokens = len(corpus.dictionary)
    if args.model != 'Transformer':
        hidden = model.init_hidden(args.batch_size)
    for batch, i in enumerate(range(0, train_data.size(0) - 1, args.bptt)):
        data, targets = get_batch(train_data, i)
        # Starting each batch, we detach the hidden state from how it was previously produced.
        # If we didn't, the model would try backpropagating all the way to start of the dataset.
        if args.use_optimizer:
            optimizer.zero_grad()
        else:
            model.zero_grad()
        if args.model == 'Transformer':
            output = model(data)
            output = output.view(-1, ntokens)
        else:
            hidden = repackage_hidden(hidden)
            output, hidden = model(data, hidden)
        loss = criterion(output, targets)
        loss.backward()

        # `clip_grad_norm` helps prevent the exploding gradient problem in RNNs / LSTMs.
        torch.nn.utils.clip_grad_norm_(model.parameters(), args.clip)
        if args.use_optimizer:
            optimizer.step()
        else:
            for p in model.parameters():
                p.data.add_(p.grad, alpha=-lr)
```

> Kaynak: [PyTorch Examples — Word-level Language Modeling](https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/main.py#L163-L194) — pytorch/examples, `word_language_model/main.py`

- `args.bptt`: sequence'i bu uzunlukta parçalara böler → **truncated BPTT** (gradient sadece bu pencere içinde geri akar).
- `repackage_hidden(hidden)`: hidden state'i graph'tan `detach` eder; değer taşınır ama gradient önceki batch'e sızmaz.
- Aynı örnekteki loglarda `ppl` = `math.exp(cur_loss)`: perplexity gerçekten cross-entropy'nin $\exp$'i.

#### Vanishing gradient daha çetrefilli

- Vanishing gradient (largest singular value < 1) durumu daha zor; clipping gibi basit bir yaması yok.
- Problem Hochreiter'in 1991 tarihli (Almanca yazılmış) tezinde zaten ortaya konmuştu ama Almanca olduğu için yaygın
  bilinmiyordu.
- Gradient, RNN denklemlerinin **recurrent kısmı** yüzünden yok olur:

$$
h_t = W_{hh}\,h_{t-1} + \text{some other terms}
$$

- Bilgiyi ne zaman memory'ye koyacağımıza karar verebilmeliyiz, yani "**neyi unutacağını öğren**" (learn what to
  forget). Bu fikir **Long Short-Term Memory (LSTM)** network'lerine götürdü.

### 8.12 LSTM: core concept

![LSTM cell: sigmoid ve tanh kapıları, pointwise çarpma/toplama](../../../DL/fig/l08_p061_1.png)

- LSTM'in çekirdek kavramları: **cell state** ve çeşitli **gate**'ler.
- Cell state, ilgili bilgiyi sequence zinciri boyunca taşıyan bir **transport highway** gibi davranır. Network'ün
  "memory"si olarak düşünebilirsin.
- Cell state teoride ilgili bilgiyi bütün sequence boyunca taşıyabilir. Erken time step'lerdeki bilgi bile sonraki
  adımlara ulaşabilir; short-term memory etkisi azalır.
- Cell state yolculuğu boyunca gate'ler aracılığıyla ona bilgi **eklenir** ya da **çıkarılır**. Gate'ler, hangi bilginin
  cell state'e gireceğine karar veren küçük neural network'lerdir; training sırasında neyin tutulup neyin unutulacağını öğrenirler.
- Bunu şöyle düşün: cell state bir fabrikadaki **konveyör bant**. Ürünler (bilgi) bant üzerinde hiç dokunulmadan
  sonuna kadar gidebilir. Bandın kenarında üç işçi (gate) var: biri bozuk ürünü banttan atar (forget), biri yeni ürün
  koyar (input), biri de banttan hangi ürünlerin vitrine çıkacağına karar verir (output).

#### Identity ilişkisi ve Constant Error Flow

(Hochreiter & Schmidhuber, "Long Short-Term Memory", Neural Computation, 1997)

- Vanilla RNN'de $h_t = \tanh\left(W \begin{pmatrix} x_t \\ h_{t-1} \end{pmatrix}\right)$, $y_t = F(h_t)$, $C_t = \text{Loss}(y_t, GT_t)$ ve

$$
\frac{\partial C_t}{\partial h_1}
= \left(\frac{\partial C_t}{\partial y_t}\right)\left(\frac{\partial y_t}{\partial h_1}\right)
= \left(\frac{\partial C_t}{\partial y_t}\right)\left(\frac{\partial y_t}{\partial h_t}\right)\left(\frac{\partial h_t}{\partial h_{t-1}}\right)\cdots\left(\frac{\partial h_2}{\partial h_1}\right)
$$

- State'ler arasında matris çarpımı yerine **identity** ilişkisi olduğunu varsay (ResNet'leri hatırla!):

$$
h_t = h_{t-1} + F(x_t) \quad\Longrightarrow\quad \frac{\partial h_t}{\partial h_{t-1}} = 1
$$

- Böylece loss geri yayılırken error **azalmaz**: buna **Constant Error Flow** denir.
- LSTM bu fikri RNN'lere uygulayıp bir **Constant Error Carousel (CEC)** kurar; gradient'ların çürümemesini sağlar.
  - Ana bileşen: zaman içinde **accumulator** gibi davranan bir memory cell.
  - Yeni state'i eski state ile bir matris çarpımı olarak hesaplamak yerine, aralarındaki **farkı** hesaplar.
    Expressivity aynı, ama gradient'lar daha iyi davranır.
  - Identity fonksiyonunun türevi, ne güzel ki, her zaman 1'dir.

$$
c_t = \underbrace{c_{t-1}}_{\text{memory}} \odot \underbrace{f_t}_{\text{forget gate}} + \underbrace{i_t}_{\text{input gate}} \odot \underbrace{\tilde{c}_t}_{\text{candidate memory}}
$$

- Yani $f = 1$ ise önceki cell state'teki bilgi bu adımdan **değişmeden** geçer.

#### LSTM cell'in bileşenleri

- LSTM standart RNN'e benzer ama her sıradan recurrent node bir **memory cell** ile değiştirilir.
  (Sonsuz precision ve memory'li bilgisayarımız olsaydı vanilla RNN de işe yarardı.)
- Her memory cell'de bir **internal state** ve multiplicative gate'ler vardır; şunlara karar verirler:
  1. verilen input internal state'i etkilesin mi (**input gate**),
  2. internal state sıfırlansın mı (**forget gate**),
  3. internal state cell'in output'unu etkilesin mi (**output gate**).
- Başka bir bakış: cell state $c$ = **long-term memory**, hidden state $h$ = **short-term memory**. Perception input
  gate'ten girer, action output gate'ten çıkar.

Notasyon: $[x_t; h_{t-1}]$ = current input ile previous hidden state'in concatenation'ı, $\sigma$ = sigmoid,
$\odot$ = element-wise çarpım.

**1) Forget gate** — eski cell state'ten hangi bilginin atılacağına karar verir.

$$
f_t = \sigma\left(W_f \begin{bmatrix} x_t \\ h_{t-1} \end{bmatrix} + b_f\right)
$$

- Previous hidden state ve current input sigmoid'den geçer; değerler 0 ile 1 arasında çıkar.
  0'a yakın = unut, 1'e yakın = tut.
- Neden sigmoid? Çünkü çıktısı $[0, 1]$ aralığında: 0 ise "forget", 1 ise "remember". Tam bir musluk/vana.

**2) Input gate + candidate** — cell state'e hangi yeni bilginin yazılacağına karar verir.

$$
i_t = \sigma\left(W_i \begin{bmatrix} x_t \\ h_{t-1} \end{bmatrix} + b_i\right),
\qquad
\tilde{c}_t = \tanh\left(W_c \begin{bmatrix} x_t \\ h_{t-1} \end{bmatrix} + b_c\right)
$$

- Sigmoid hangi değerlerin güncelleneceğini seçer (0 = önemsiz, 1 = önemli).
- $\tanh$ değerleri $[-1, 1]$ arasına sıkıştırarak network'ü regüle eder; "aday" yeni içeriği üretir.
- İkisi çarpılır: $i_t \odot \tilde{c}_t$. Sigmoid çıktısı, $\tanh$ çıktısından hangi bilginin tutulmaya değer olduğunu seçer.

**3) Cell state update** — long-term memory güncellenir.

$$
c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t
$$

- Önce cell state forget vektörüyle pointwise çarpılır (0'a yakın değerlerle çarpılanlar düşer: önceki state'in
  ilgisiz kısımlarını unut).
- Sonra input gate çıktısı pointwise **toplanır**; cell state network'ün ilgili bulduğu yeni değerlerle güncellenir.
- Kritik nokta: $f_t$ ile **element-wise** çarpım var, $W$ ile **matris çarpımı yok**.

**4) Output gate** — bir sonraki hidden state'in ne olacağına karar verir.

$$
o_t = \sigma\left(W_o \begin{bmatrix} x_t \\ h_{t-1} \end{bmatrix} + b_o\right),
\qquad
h_t = o_t \odot \tanh(c_t)
$$

- Hidden state önceki input'lar hakkında bilgi içerir ve prediction için de kullanılır (short-term memory).
- Yeni güncellenmiş cell state $\tanh$'tan geçer, sigmoid çıktısıyla çarpılır: hidden state'in hangi bilgiyi taşıyacağı seçilir.
- Yeni cell state ve yeni hidden state bir sonraki time step'e aktarılır.

**Hepsi tek kutuda** (CS231n gösterimi, $g$ = candidate):

$$
\begin{pmatrix} i \\ f \\ o \\ g \end{pmatrix}
= \begin{pmatrix} \sigma \\ \sigma \\ \sigma \\ \tanh \end{pmatrix} W \begin{pmatrix} h_{t-1} \\ x_t \end{pmatrix},
\qquad
c_t = f \odot c_{t-1} + i \odot g,
\qquad
h_t = o \odot \tanh(c_t)
$$

| Gate | Activation | Soru | Etkilediği şey |
|---|---|---|---|
| Forget $f_t$ | sigmoid | Eski memory'nin ne kadarı kalsın? | $c_{t-1}$ |
| Input $i_t$ | sigmoid | Yeni adayın ne kadarı yazılsın? | $\tilde{c}_t$ |
| Candidate $\tilde{c}_t$ | tanh | Yazılacak yeni içerik ne? | $c_t$ |
| Output $o_t$ | sigmoid | Memory'nin ne kadarı dışarı gösterilsin? | $h_t$ |

#### Sayısal örnek (adımlar: Tom Yeh'in slayttaki örneğinin akışı)

Slayttaki örnek: input sequence $X = (X_1, X_2, X_3)$, hidden state $h$ ($d = 2$), memory $c$ ($d = 2$), weight
matrisleri $W_f, W_c, W_i, W_o$; $h_0 = [1, 1]^\top$, $c_0 = [0.3, -0.5]^\top$ ile başlar ve her $t$ için şu
adımları uygular:

1. **Initialize:** $h_0$ ve $c_0$'ı ata.
2. **Linear transform:** dört weight matrisini $[x_t; h_{t-1}]$ concatenation'ı ile çarp (henüz activation yok).
3. **Non-linear transform:** forget, input ve output gate'lere sigmoid; candidate memory'ye $\tanh$ uygula.
4. **Update memory:** $c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t$
5. **Update hidden state:** $h_t = o_t \odot \tanh(c_t)$
6. $t = 2$, $t = 3$ için: önceki $h$ ve $c$'yi kopyala, 2–5'i tekrarla.

Aynı akışı scalar ($d = 1$) bir örnekle elle yapalım. Linear transform'dan çıkan pre-activation'lar şöyle olsun:
forget $= 1$, input $= 0$, candidate $= 0.5$, output $= 2$; ve $c_{t-1} = 0.3$.

| Adım | Hesap | Sonuç |
|---|---|---|
| Forget gate | $f_t = \sigma(1)$ | $0.731$ |
| Input gate | $i_t = \sigma(0)$ | $0.5$ |
| Candidate | $\tilde{c}_t = \tanh(0.5)$ | $0.462$ |
| Output gate | $o_t = \sigma(2)$ | $0.881$ |
| Memory | $c_t = 0.731 \cdot 0.3 + 0.5 \cdot 0.462$ | $0.219 + 0.231 = 0.450$ |
| Hidden | $h_t = 0.881 \cdot \tanh(0.450)$ | $0.881 \cdot 0.422 = 0.372$ |

> Not: bu scalar örnek slayttan değil, açıklama amaçlı yazıldı.

```python
>>> rnn = nn.LSTMCell(10, 20)  # (input_size, hidden_size)
>>> input = torch.randn(2, 3, 10)  # (time_steps, batch, input_size)
>>> hx = torch.randn(3, 20)  # (batch, hidden_size)
>>> cx = torch.randn(3, 20)
>>> output = []
>>> for i in range(input.size()[0]):
...     hx, cx = rnn(input[i], (hx, cx))
...     output.append(hx)
>>> output = torch.stack(output, dim=0)
```

> Kaynak: [PyTorch — torch.nn.LSTMCell](https://github.com/pytorch/pytorch/blob/89920e2fd72ab4d0a24ae142bd122d6b4f120be4/torch/nn/modules/rnn.py#L1709-L1719) — pytorch/pytorch, `torch/nn/modules/rnn.py` (docstring; yayımlanmış hâli: [docs.pytorch.org](https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTMCell.html))

- `LSTMCell` tek bir time step'tir; döngüyü sen yazarsın. `nn.LSTM` aynı işi bütün sequence için (cuDNN ile hızlı) yapar.

#### LSTM'e farklı bir perspektif: gradient neden yaşıyor?

![LSTM'de c üzerinden backpropagation: sadece f ile element-wise çarpım](../../../DL/fig/l08_p077_1.png)

- Vanishing gradient problemi **tamamen yok olmadı**: $h_t$ hâlâ $h_{t-1}$'e (gate'ler üzerinden) bağlı.
- Ama memory cell'deki **toplama** (residual connection'a benzer) $f = 1$ ile gradient'ın yok olmasını engelleyebilir.
- $c_t$'den $c_{t-1}$'e backpropagation: sadece $f$ ile element-wise çarpım, $W$ ile matris çarpımı yok.

$$
\frac{\partial c_t}{\partial c_{t-1}} \approx \text{diag}(f_t)
\quad\Longrightarrow\quad
\frac{\partial c_t}{\partial c_{t-k}} \approx \prod_{j=t-k+1}^{t} \text{diag}(f_j)
$$

- Vanilla RNN'deki $\prod \text{diag}(1-h_j^2)\,W_{hh}$ ile kıyasla: (1) hep aynı $W$ çarpılmıyor, her adımın $f_j$'si farklı;
  (2) $f_j$ network tarafından öğreniliyor, gerektiğinde 1'e yakın tutulabiliyor.
  (Yaklaşık işareti: $f_t$, $i_t$, $\tilde{c}_t$ de $h_{t-1}$ üzerinden dolaylı olarak $c_{t-1}$'e bağlı; o yollar ihmal edildi.)

![Cell state boyunca kesintisiz gradient akışı](../../../DL/fig/l08_p078_1.png)

- $c_0 \to c_1 \to c_2 \to c_3$ boyunca **uninterrupted gradient flow**. ResNet'teki skip connection'lara benzer.
- Pratik ipucu (summary'den): forget gate bias'ı **büyük pozitif** initialize edilmiş LSTM en iyi çalışan
  konfigürasyondu (transformer'lardan önce). Sebep: training başında $f \approx 1$ → gradient highway baştan açık.

#### LSTM varyantı: Peephole LSTM

- Standart LSTM'de gate'ler sadece önceki time step'in output'unu ($h_{t-1}$) görür; output gate kapalıysa bu 0'a
  yakındır. Oysa bu gate'ler CEC cell'ini kontrol ediyor ve cell'in içeriğini göremiyorlar.
- **Peephole connection** ekle: bütün gate layer'ları cell state'e de bakar.

$$
f_t = \sigma\left(W_f \begin{bmatrix} x_t \\ h_{t-1} \\ c_{t-1} \end{bmatrix} + b_f\right),
\qquad
c_t = f_t \odot c_{t-1} + i_t \odot \tanh\left(W \begin{bmatrix} x_t \\ h_{t-1} \end{bmatrix}\right),
\qquad
h_t = o_t \odot \tanh c_t
$$

- $i_t$ için de benzer şekilde $c_{t-1}$; $o_t$ için $c_t$ kullanılır.

### 8.13 GRU (Gated Recurrent Unit)

- LSTM'in **sadeleştirilmiş** versiyonu (Cho et al., 2014):
  - Forget ve input gate'i tek bir **update gate**'te birleştirir.
  - Cell state ile hidden state'i birleştirir (ayrı $c$ yok).
- LSTM'den **daha az parametre**; bazı task'lerde LSTM'i geçtiği gösterilmiştir.
- Sadece 2 gate: **reset** ve **update**.

![GRU: reset ve update gate, sezgi](../../../DL/fig/l08_p082_1.png)

$$
\begin{aligned}
r_t &= \sigma\left(W_r \begin{bmatrix} x_t \\ h_{t-1} \end{bmatrix} + b_r\right) && \text{reset gate}\\
\tilde{h}_t &= \tanh\left(W \begin{bmatrix} x_t \\ r_t \odot h_{t-1} \end{bmatrix}\right) && \text{candidate hidden state}\\
z_t &= \sigma\left(W_z \begin{bmatrix} x_t \\ h_{t-1} \end{bmatrix} + b_z\right) && \text{update gate}\\
h_t &= (1 - z_t) \odot h_{t-1} + z_t \odot \tilde{h}_t && \text{final memory}
\end{aligned}
$$

- **Reset gate** $r_t$: hidden ve input state'e bakarak hesaplanır. 0'a yakınsa önceki memory'yi **yok sayar**, sadece
  yeni input bilgisini saklar → model gelecekte ilgisiz olacak bilgiyi atabilir.
- **Update gate** $z_t$: geçmiş state'in şimdi ne kadar önemli olduğunu kontrol eder. Slayttaki konvansiyonda
  $z_t \approx 0$ ise $h_t \approx h_{t-1}$: o unit'teki bilgi birçok time step boyunca **kopyalanır** → less vanishing gradient.
- Final memory $h_t$, current ve previous time step'leri birleştirir.
- Short-term dependency'leri olan unit'lerde reset gate çok aktiftir.
- Konvansiyon uyarısı: slaytın sağ tarafındaki madde "if $z$ close to 1, then we can copy information" diyor; bu,
  $h_t = z_t \odot h_{t-1} + (1 - z_t) \odot \tilde{h}_t$ yazan konvansiyon (PyTorch, Cho et al.) için doğrudur. Slaytın
  kendi formülünde roller ters: kopyalama $z \approx 0$'da olur. İkisi de aynı model, sadece $z$'nin anlamı çevrilmiş.

| | Vanilla RNN | LSTM | GRU |
|---|---|---|---|
| State | $h$ | $h$ ve $c$ | $h$ |
| Gate sayısı | 0 | 3 (forget, input, output) | 2 (reset, update) |
| Parametre (aynı hidden size) | $1\times$ | $\approx 4\times$ | $\approx 3\times$ |
| Long-term dependency | Zayıf | İyi | İyi |
| Training hızı | En hızlı | En yavaş | Orta |

```python
>>> rnn = nn.GRU(10, 20, 2)
>>> input = torch.randn(5, 3, 10)
>>> h0 = torch.randn(2, 3, 20)
>>> output, hn = rnn(input, h0)
```

> Kaynak: [PyTorch — torch.nn.GRU](https://github.com/pytorch/pytorch/blob/89920e2fd72ab4d0a24ae142bd122d6b4f120be4/torch/nn/modules/rnn.py#L1329-L1334) — pytorch/pytorch, `torch/nn/modules/rnn.py` (docstring; yayımlanmış hâli: [docs.pytorch.org](https://docs.pytorch.org/docs/stable/generated/torch.nn.GRU.html))

Hepsini bir arada gösteren model (embedding → RNN/LSTM/GRU → linear decoder), PyTorch'un resmî örneğinden:

```python
class RNNModel(nn.Module):
    """Container module with an encoder, a recurrent module, and a decoder."""

    def __init__(self, rnn_type, ntoken, ninp, nhid, nlayers, dropout=0.5,
                 tie_weights=False):
        super(RNNModel, self).__init__()
        self.ntoken = ntoken
        self.drop = nn.Dropout(dropout)
        self.encoder = nn.Embedding(ntoken, ninp)
        if rnn_type in ['LSTM', 'GRU']:
            self.rnn = getattr(nn, rnn_type)(ninp, nhid, nlayers, dropout=dropout)
        else:
            try:
                nonlinearity = {'RNN_TANH': 'tanh', 'RNN_RELU': 'relu'}[rnn_type]
            except KeyError as e:
                raise ValueError( """An invalid option for `--model` was supplied,
                                 options are ['LSTM', 'GRU', 'RNN_TANH' or 'RNN_RELU']""") from e
            self.rnn = nn.RNN(ninp, nhid, nlayers, nonlinearity=nonlinearity, dropout=dropout)
        self.decoder = nn.Linear(nhid, ntoken)
```

```python
    def forward(self, input, hidden):
        emb = self.drop(self.encoder(input))
        output, hidden = self.rnn(emb, hidden)
        output = self.drop(output)
        decoded = self.decoder(output)
        decoded = decoded.view(-1, self.ntoken)
        return F.log_softmax(decoded, dim=1), hidden
```

> Kaynak: [PyTorch Examples — Word-level Language Modeling, model.py](https://github.com/pytorch/examples/blob/acc295dc7b90714f1bf47f06004fc19a7fe235c4/word_language_model/model.py#L6-L54) — pytorch/examples, `word_language_model/model.py` (uyarlanmıştır: `__init__` imzası satır uzunluğu için ikiye bölündü, weight tying ve `init_weights` kısmı çıkarıldı)

- `nn.Embedding(ntoken, ninp)`: 8.2'deki "learned encoding"in ta kendisi; integer id → dense vektör tablosu.

### 8.14 Summary

- RNN'ler, time step'ler boyunca state bilgisi taşıyarak **değişken uzunlukta** input ve output işleyebilir.
- Çeşitli input-output senaryoları mümkündür (single/multiple).
- RNN'ler **stack** edilebilir ya da **bi-directional** olabilir.
- Vanilla RNN'ler, vanishing gradient problemini **CEC** ile ele alan LSTM'lerle iyileştirilir.
- Exploding gradient'lar **gradient clipping** ile halledilir.
- LSTM'ler task'e göre peephole connection vb. ile değiştirilebilir.
- GRU gibi mimariler LSTM'den az parametreye sahiptir ve daha iyi performans gösterebilir.
- Büyük pozitif forget gate bias'lı LSTM en iyi çalışandı (transformer'lardan önce).

### Sık yapılan hatalar / sınav tuzakları

- **Perplexity'yi modelin ürettiği cümle üzerinden hesaplamak.** PPL, **reference** token'lara modelin verdiği
  olasılıklardan hesaplanır.
- **BLEU'da clipping'i unutmak** ve **case** tutarsızlığı. Ayrıca herhangi bir $p_n = 0$ ise smoothing'siz BLEU tam 0'dır.
- **BLEU = precision, ROUGE = recall** ayrımını karıştırmak; brevity penalty'nin sadece $c \le r$ iken devreye girdiğini unutmak.
- **"RNN her time step için ayrı weight öğrenir"** demek. Hayır: weight'ler **shared**; unfolded hâli sadece bir çizim.
- **Gradient clipping vanishing gradient'ı çözer** sanmak. Clipping sadece **exploding** içindir; vanishing için gated
  mimari (LSTM/GRU) gerekir.
- **"LSTM vanishing gradient'ı tamamen çözer"** demek. Azaltır; $f_t < 1$ ise $c$ yolunda da gradient küçülür ve
  $h$ yolu hâlâ $W$ çarpımları içerir.
- **Gate activation'larını karıştırmak:** gate'ler sigmoid ($[0,1]$, "ne kadar"), candidate ve output dönüşümü tanh ($[-1,1]$, "ne").
- **Cell state ile hidden state'i karıştırmak:** $c_t$ long-term memory (dışarı doğrudan çıkmaz), $h_t$ short-term
  memory ve cell'in output'u.
- **GRU'da $z_t$ konvansiyonu:** formülü yazmadan "z büyükse kopyalar" deme; hangi terimin $z$ ile çarpıldığına bak.
- **Bi-directional RNN'i language model / generation için kullanmak:** gelecek token'ı gördüğü için geçersiz.
- **Truncated BPTT'de hidden state'i detach etmemek:** graph bütün dataset boyunca uzar, memory patlar.
- **Word2vec'te CBOW / Skip-Gram yönünü ters söylemek:** CBOW context → target, Skip-Gram target → context.

### Endüstride

- **Embedding:** yeni projelerde statik Word2vec yerine transformer tabanlı contextual embedding'ler kullanılır;
  Word2vec/fastText hâlâ hafif, CPU'da çalışan baseline'lar ve domain'e özel küçük corpus'lar için tercih edilir
  (araç: `gensim`).
- **Sequence modelleri:** NLP'de RNN/LSTM'in yerini büyük ölçüde transformer aldı. LSTM/GRU hâlâ şuralarda
  yaşıyor: time-series forecasting ve anomaly detection (sensor, log, metrik verisi), on-device / düşük latency'li
  streaming modeller (speech, klavye tahmini), küçük veriyle çalışan tabular-sequence problemleri.
- **Araçlar:** PyTorch `nn.LSTM` / `nn.GRU` (cuDNN kernel'leri ile), değişken uzunluklu batch'ler için
  `torch.nn.utils.rnn.pack_padded_sequence`, clipping için `torch.nn.utils.clip_grad_norm_`.
- **Metrikler:** çeviri için BLEU hâlâ raporlanır ama `sacreBLEU` gibi standart tokenization'lı implementasyonlarla;
  yanında chrF, COMET gibi metrikler ve insan değerlendirmesi kullanılır. Summarization için ROUGE. LLM'lerde
  perplexity training/validation takibinde standarttır.
- **Data engineering açısı:** sequence'leri uzunluğa göre bucket'lamak (benzer uzunluklar aynı batch) padding'i ve
  GPU israfını ciddi azaltır; bu, slayttaki "mini-batch creation strategy" maddesinin pratikteki karşılığıdır.

### Kaynaklar

- Mikolov, T., Chen, K., Corrado, G., Dean, J. (2013). *Efficient Estimation of Word Representations in Vector Space.* [arXiv:1301.3781](https://arxiv.org/abs/1301.3781)
- Papineni, K., Roukos, S., Ward, T., Zhu, W.-J. (2002). *BLEU: a Method for Automatic Evaluation of Machine Translation.* ACL 2002. [aclanthology.org/P02-1040](https://aclanthology.org/P02-1040/)
- Hochreiter, S., Schmidhuber, J. (1997). *Long Short-Term Memory.* Neural Computation 9(8), 1735–1780. [doi:10.1162/neco.1997.9.8.1735](https://doi.org/10.1162/neco.1997.9.8.1735)
- Pascanu, R., Mikolov, T., Bengio, Y. (2013). *On the difficulty of training Recurrent Neural Networks.* ICML 2013. [arXiv:1211.5063](https://arxiv.org/abs/1211.5063)
- Cho, K. et al. (2014). *Learning Phrase Representations using RNN Encoder-Decoder for Statistical Machine Translation.* [arXiv:1406.1078](https://arxiv.org/abs/1406.1078)
- Sutskever, I., Vinyals, O., Le, Q. V. (2014). *Sequence to Sequence Learning with Neural Networks.* [arXiv:1409.3215](https://arxiv.org/abs/1409.3215)
- Bahdanau, D., Cho, K., Bengio, Y. (2014). *Neural Machine Translation by Jointly Learning to Align and Translate.* [arXiv:1409.0473](https://arxiv.org/abs/1409.0473)
- Zaremba, W., Sutskever, I., Vinyals, O. (2014). *Recurrent Neural Network Regularization.* [arXiv:1409.2329](https://arxiv.org/abs/1409.2329)
- Vinyals, O., Toshev, A., Bengio, S., Erhan, D. (2014). *Show and Tell: A Neural Image Caption Generator.* [arXiv:1411.4555](https://arxiv.org/abs/1411.4555)
- Karpathy, A., Fei-Fei, L. (2014). *Deep Visual-Semantic Alignments for Generating Image Descriptions.* [arXiv:1412.2306](https://arxiv.org/abs/1412.2306)
- Zhang, A., Lipton, Z. C., Li, M., Smola, A. J. *Dive into Deep Learning*, Bölüm 9.7 "Backpropagation Through Time" ve 10.1 "LSTM". [d2l.ai/chapter_recurrent-neural-networks/bptt.html](https://d2l.ai/chapter_recurrent-neural-networks/bptt.html), [d2l.ai/chapter_recurrent-modern/lstm.html](https://d2l.ai/chapter_recurrent-modern/lstm.html)
- Olah, C. (2015). *Understanding LSTM Networks.* [colah.github.io](https://colah.github.io/posts/2015-08-Understanding-LSTMs/)
