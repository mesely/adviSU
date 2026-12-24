---
course: NLP
course_title: "Natural Language Processing"
title: "Week 4 — Language Models and N-grams"
language: tr
source: NLP/07_week4_language_models_ngrams.md
covers:
  - "Language model nedir, word prediction neden önemli (spell checking, speech recognition, LLM'lerin temeli)."
  - "Probability theory vs. estimation theory, Maximum Likelihood Estimation (MLE) ve sentence-level MLE'nin sorunları."
  - "Chain rule, Markov assumption ve N-gram independence assumption (unigram, bigram, trigram); `<s>`/`</s>` token'ları."
  - "Bigram MLE örnekleri (I am Sam, Berkeley Restaurant Project), log probability ile underflow'dan kaçınma, toolkit'ler (SRILM, KenLM)."
  - "Evaluation: extrinsic vs. intrinsic, train/dev/test, perplexity; Shannon's method ile cümle üretimi (Shakespeare, WSJ)."
sections:
  - {line: 49, title: "Learning goals (Week 4)"}
  - {line: 57, title: "Language Models"}
  - {line: 88, title: "Language Modeling (LM) Formalization"}
  - {line: 106, title: "How to estimate probabilities?"}
  - {line: 146, title: "From sentences to smaller parts: the Chain Rule"}
  - {line: 186, title: "Markov Assumption"}
  - {line: 205, title: "N-gram Independence Assumption"}
  - {line: 265, title: "Beginning / End of Sequence"}
  - {line: 281, title: "Problems with N-gram models"}
  - {line: 292, title: "N-gram Probability Estimation — I am Sam"}
  - {line: 314, title: "Berkeley Restaurant Project"}
  - {line: 381, title: "Additional notes: log probabilities"}
  - {line: 400, title: "N-gram LM Toolkits"}
  - {line: 454, title: "Evaluation of N-gram models"}
  - {line: 491, title: "Perplexity"}
  - {line: 537, title: "Shannon's Method — generating sentences"}
  - {line: 601, title: "Learning goals (Week 4) — revisited"}
  - {line: 608, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 618, title: "Endüstride"}
  - {line: 624, title: "Pratik"}
  - {line: 633, title: "Kaynaklar"}
---

## Week 4 — Language Models and N-grams

**Bu bölümde:**

- Language model nedir, word prediction neden önemli (spell checking, speech recognition, LLM'lerin temeli).
- Probability theory vs. estimation theory, Maximum Likelihood Estimation (MLE) ve sentence-level MLE'nin sorunları.
- Chain rule, Markov assumption ve N-gram independence assumption (unigram, bigram, trigram); `<s>`/`</s>` token'ları.
- Bigram MLE örnekleri (I am Sam, Berkeley Restaurant Project), log probability ile underflow'dan kaçınma, toolkit'ler (SRILM, KenLM).
- Evaluation: extrinsic vs. intrinsic, train/dev/test, perplexity; Shannon's method ile cümle üretimi (Shakespeare, WSJ).

> Ana kaynak: Jurafsky & Martin, *Speech and Language Processing* (SLP3), Chapter 3 "N-gram Language Models". Large language models ayrıca Week 12'de.

### Learning goals (Week 4)

1. Describe language models.
2. Calculate word-level and sentence-level prediction probabilities.
3. Define N-gram models.
4. Evaluate N-gram models.
5. (Week 4.2) Apply smoothing, interpolation and backoff to n-gram probability estimation — bir sonraki bölümde.

### Language Models

Language models are crucial in predicting the next word in a sentence or the probability of a given sentence being valid within a language.

- **Word prediction:** In the sentence *"The food they made in Masterchef Türkiye yesterday looked …"*, words like **delicious**, **savory**, **flavorful** or **complicated** would have a higher probability of appearing than ***unicorn**, ***wall** or ***car**, because they are contextually appropriate given the subject of food.
- **Assigning probabilities:** A language model assigns a probability to each word that could potentially follow in a sentence:
    - "delicious" might have a high probability,
    - "wall" or "car" would have low probabilities because they are contextually irrelevant in a sentence about food.
- Bir LM iki şey yapabilir: (1) her olası **sonraki kelimeye** olasılık vermek, (2) **bütün bir cümleye** olasılık vermek.

![Language model bir context alıp olası sonraki kelimeler üzerinde olasılık dağılımı veriyor: "So long and thanks for" → all .44, the .33, your .15, that .08](../../../NLP/fig/nlpA_book_slp3_fig1_2.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 1.2 — [Chapter 1 "Introduction" PDF](https://web.stanford.edu/~jurafsky/slp3/1.pdf)

Figürdeki kutu bir LLM ama arayüz n-gram modelle aynı: girdi context, çıktı $P(w \mid \text{context})$ dağılımı. Bu hafta bu dağılımı sayımlardan (MLE) tahmin ediyoruz; LLM'ler aynı dağılımı neural network ile öğreniyor.

This approach allows a language model to generate coherent sentences, predict the next words, or assign a likelihood to an entire sentence.

#### Why is word prediction important?

- **Grammar or spell checking:**
    - When two candidate words have the same edit distance (Week 3), word prediction helps choose the correct one based on the surrounding context — en yüksek olasılıklı kelimeyi seç.
    - Example: *"You're results are out"* → *"Your results are out"*.
- **Higher probability selection:** If two words are equally close in spelling but one fits the sentence better, the model chooses the one that makes most sense in that context.
- **Speech recognition:** Word prediction corrects misheard phrases. If the system hears *"I will be bassoon dish"*, context helps infer *"I will be back soonish"*.
- **Underlying mechanism for Large Language Models (LLMs):**
    - Word prediction is the core training objective of LLMs. LLMs use huge amounts of training data to learn to predict words.
    - **Left-to-right (autoregressive) LMs** such as GPT learn to predict the next word from the preceding words.
    - LLMs generate text by predicting the next word over and over again — bu bazen modelin aynı şeyleri tekrar etmesine (loop'a girmesine) yol açar.
    - Not: BERT gibi modeller left-to-right değil, **masked language model**'dir (iki yönlü bağlamdan maskelenmiş kelimeyi tahmin eder); "next word prediction" tanımı özellikle GPT tarzı decoder modeller için geçerlidir.

### Language Modeling (LM) Formalization

The primary goal of language modeling is either:

- **Compute the probability of a sentence** (sequence of words $W$):

$$
P(W) = P(w_1, w_2, w_3, \ldots, w_n)
$$

- **Compute the probability of the next word** given the previous words:

$$
P(w_n \mid w_1, w_2, w_3, \ldots, w_{n-1})
$$

An LM computes either the **sentence-level prediction** or the **word-level prediction** — bu ikisi chain rule ile birbirine bağlı (aşağıda).

### How to estimate probabilities?

#### Probability theory vs. estimation theory

| | Probability theory | Estimation theory |
|---|---|---|
| Ne biliyoruz? | Gerçek olasılıklar biliniyor/hesaplanabiliyor | Gerçek olasılıklar bilinmiyor, sadece **data** var |
| Örnek | 5 hearts + 4 spades olan bir deste; rastgele bir kart çekince heart gelme olasılığı | Desteden yerine koyarak 10 kez çektim: 6 heart, 4 spade. Sonraki çekişte spade gelme olasılığı? |
| Cevap | $P(\text{heart}) = \frac{5}{9} \approx 0.56$ | $\hat{P}(\text{spade}) = \frac{4}{10} = 0.4$ (gözleme dayalı **tahmin**) |

- İlk durumda olasılık bilinen gerçeklerden hesaplanır; ikinci durumda gözlemler **evidence**'tır ve soru **estimation theory** gerektirir.
- Dil modellemede hep ikinci durumdayız: elimizde corpus var, gerçek dağılım yok.

#### Maximum Likelihood Estimation (MLE)

One common method to estimate probabilities from data is **MLE**: count occurrences of the event and divide by the total number of observations of the context.

$$
P(\text{delicious} \mid \text{The food they made in Masterchef Türkiye yesterday looked}) =
\frac{C(\text{The food ... looked delicious})}{C(\text{The food ... looked})}
$$

- $C(X)$: $X$ dizisinin corpus'ta kaç kez geçtiği.
- Yani "delicious"un bu bağlamdan sonra kaç kez geldiğini sayıp bağlamın toplam geçiş sayısına bölüyoruz. Sonuç, bağlam verildiğinde sonraki kelimenin "delicious" olma olasılığıdır.

#### Sentences that have never occurred

> *Danilo chef devoured the cabbages hastily*  vs.  *hastily pumpkins the loch walk*

- Neither sentence appears in any corpus → MLE ile ikisi için de $C(\text{sentence}) = 0$.
- Ama biri grammatical ve anlamlı, diğeri değil. **Sentence-level MLE iyi çalışmaz.**

#### The problem with MLE

- There are too many possible sentences and too many counts to compute.
- **Data sparsity** is a significant issue.
    - İlk hafta gördük: corpus'lardaki kelimelerin çoğu sadece bir kez geçiyor (Zipf, hapax legomena). Bu nadir kelimelerin hepsinin olasılığı eşit mi?
- There is not enough observation data to estimate these probabilities by just counting.
- Especially for whole sentences, the specific word order might not appear at all.

### From sentences to smaller parts: the Chain Rule

**Soru:** $P(W)$ veya $P(w_n \mid w_1, \ldots, w_{n-1})$'i, cümlenin daha küçük parçalarını birleştirerek hesaplayabilir miyiz? N-gram LM'lerin arkasındaki fikir tam olarak bu: cümleyi doğrudan saymak yerine her kelimenin önceki kelimeler verildiğinde olasılığını tahmin et ve bunları birleştir. Böylece eğitimde birebir görülmemiş cümlelere de olasılık verebiliriz.

**Chain rule reminder.** Conditional probability tanımından:

$$
P(B \mid A) = \frac{P(A, B)}{P(A)} \quad \Rightarrow \quad P(A, B) = P(A)\,P(B \mid A)
$$

Daha fazla değişkenle:

$$
P(A, B, C, D) = P(A)\,P(B \mid A)\,P(C \mid A, B)\,P(D \mid A, B, C)
$$

Genel hâli:

$$
P(x_1, x_2, \ldots, x_n) = P(x_1)\,P(x_2 \mid x_1)\,P(x_3 \mid x_1, x_2) \cdots P(x_n \mid x_1, \ldots, x_{n-1})
= \prod_{k=1}^{n} P(x_k \mid x_{1:k-1})
$$

#### Joint probability of words in a sentence

$$
\begin{aligned}
P(\text{The food they made in Masterchef Türkiye yesterday looked}) = {} & P(\text{The}) \times P(\text{food} \mid \text{The}) \times P(\text{they} \mid \text{The food}) \\
& \times P(\text{made} \mid \text{The food they}) \times P(\text{in} \mid \text{The food they made}) \\
& \times P(\text{Masterchef} \mid \text{The food they made in}) \\
& \times P(\text{Türkiye} \mid \text{The food they made in Masterchef}) \\
& \times P(\text{yesterday} \mid \text{The food ... Türkiye}) \\
& \times P(\text{looked} \mid \text{The food ... yesterday})
\end{aligned}
$$

- **Chain rule in action:** her kelimenin olasılığı kendinden önceki **tüm** kelimelere koşullanıyor; bu koşullu olasılıklar çarpılarak cümlenin olasılığı bulunuyor.
- **Data sparsity problem:** Gerçek corpus'larda bu uzun bağlamların çoğu hiç geçmez ya da çok az geçer. Örneğin "Masterchef Türkiye yesterday" ifadesi için olasılık tahmin edecek kadar veri muhtemelen yok.
- **Implication:** Chain rule teoride doğru bir yol ama pratikte gereken tüm olasılıkları tahmin edecek veri yok — "too many probabilities that may be sparse in the data!" Bu yüzden N-gram varsayımları ve smoothing gerekiyor.

### Markov Assumption

The **Markov assumption** simplifies probability estimation by assuming that the future state (next word) depends only on the current state (the immediately preceding word), not on the entire history.

- **Memoryless property:** Model, son kelimeden öncesini "hatırlamaz".
- **Simplification:** Bütün geçmiş yerine sadece son kelimeye bakarız.

$$
P(\text{delicious} \mid \text{The food they made in Masterchef Türkiye yesterday looked}) \approx P(\text{delicious} \mid \text{looked})
$$

Genel notasyonla (bigram):

$$
P(w_n \mid w_{1:n-1}) \approx P(w_n \mid w_{n-1})
$$

Bu, hesaplama yükünü ve gereken veri miktarını ciddi şekilde azaltır.

### N-gram Independence Assumption

Instead of relying only on the last word, we let the next word's probability depend on the **last $N-1$ words**. An **N-gram** is a sequence of $N$ words.

$$
P(w_n \mid w_{1:n-1}) \approx P(w_n \mid w_{n-N+1:n-1})
$$

- $w_{n-N+1:n-1}$: son $N-1$ kelime (bağlam). Bigram için $N=2$ → 1 kelimelik bağlam; trigram için $N=3$ → 2 kelimelik bağlam.

| Model | $N$ | Bağlam | Örnek |
|---|---|---|---|
| Unigram | 1 | yok | $P(\text{delicious})$ |
| Bigram | 2 | son 1 kelime | $P(\text{delicious} \mid \text{looked})$ |
| Trigram | 3 | son 2 kelime | $P(\text{delicious} \mid \text{yesterday looked})$ |

- $N$ büyüdükçe daha çok bağlam kullanılır, ama karmaşıklık ve veri ihtiyacı da artar (sparsity büyür).

Cümle olasılığı (bigram varsayımıyla):

$$
P(w_{1:n}) \approx \prod_{k=1}^{n} P(w_k \mid w_{k-1})
$$

#### Unigram and bigram model generation

- **Unigram:** Üretilen cümledeki kelimeler birbirinden kopuk; çünkü unigram modelde kelimeler arası sıra/ilişki önemsiz, sadece tek tek kelimelerin frekansı kullanılır.
    - *"To him swallowed confess hear both . Which . Of save on trail for are ay device and rote life have"*
    - *"Months the my and issue of year foreign new exchange's September were recession exchange new endorsed a acquire to six executives"*
- **Bigram:** Her kelime bir öncekine göre tahmin edilir. Bazı kelime ilişkileri yakalanır ama cümleler hâlâ kopuk ve derin anlamsal bağdan yoksun, çünkü sadece bir önceki kelimeye bakılıyor.
    - *"Why dost stand forth thy canopy, forsooth; he is this palpable hit the King Henry. Live king. Follow."*
    - *"Last December through the way to preserve the Hudson corporation N. B. E. C. Taylor would seem to complete the major central planners …"*

#### Trigram independence

With the trigram assumption, all of the following have **equal** probability:

- $P(\text{delicious} \mid \text{Her food yesterday looked})$
- $P(\text{delicious} \mid \text{The cat yesterday looked})$
- $P(\text{delicious} \mid \text{The exam yesterday looked})$

Hepsi $P(\text{delicious} \mid \text{yesterday looked})$'a eşit. Yani varsayım her zaman iyi değil (anlamı çok farklı cümleler aynı olasılığı alıyor) **ama data sparsity problemini azaltıyor.**

#### Coming back to estimation with counts

Trigram varsayımıyla MLE:

$$
P(\text{delicious} \mid \text{yesterday looked}) = \frac{C(\text{yesterday, looked, delicious})}{C(\text{yesterday, looked})}
$$

- $C(\text{yesterday, looked, delicious})$: "yesterday looked delicious" trigram'ının corpus'taki sayısı.
- $C(\text{yesterday, looked})$: "yesterday looked" bigram'ının sayısı.

Genel N-gram MLE:

$$
P(w_n \mid w_{n-N+1:n-1}) = \frac{C(w_{n-N+1:n-1}\, w_n)}{C(w_{n-N+1:n-1})}
$$

### Beginning / End of Sequence

Kısa diziler için trigram modellerde cümle başı ve sonu sorun yaratır:

- **Beginning:** İlk kelimenin önünde trigram kuracak iki kelime yok.
- **End:** Cümlenin bitip bitmediğini modellemek için bir "son" olayına ihtiyaç var.

Çözüm: özel token'lar.

- `<s>` cümle başı, `</s>` cümle sonu.
- *"The food is delicious"* → `<s> The food is delicious </s>` (trigram için başa genelde iki tane `<s>` konur: `<s> <s> The …`).
- Başta: $P(\text{The} \mid \langle s \rangle)$ — "The"nin cümlenin ilk kelimesi olma olasılığı.
- Sonda: $P(\langle /s \rangle \mid \text{is, delicious})$ — "is delicious"tan sonra cümlenin bitme olasılığı.
- $P(\langle /s \rangle \mid \text{the, short})$ düşükse, "the short" iyi bir cümle sonu değil demektir.
- `</s>` ayrıca olasılıkların tüm (farklı uzunluktaki) cümleler üzerinde toplamının 1 olmasını sağlar (SLP3 3.1).

### Problems with N-gram models

- Trigram unigram/bigram'dan daha iyi görünüyor, ama:
- **Limited context:** Trigram sadece son iki kelimeye bakar; cümlenin tamamını göremez.
- **Long-distance dependencies yakalanamaz:** *"The food they made in Masterchef Türkiye yesterday looked delicious"* cümlesinde "delicious" aslında "The food"a bağlı; trigram sadece "yesterday looked"a bakar.

**Solution: Large Language Models (LLMs)**

- Çok daha uzun bağlamları işleyebilirler (cümle, paragraf, doküman).
- **Embeddings:** Kelimeleri sürekli bir vektör uzayında temsil eder, anlamsal ilişkileri yakalar → ezberin ötesinde, daha akıcı ve anlamlı **novel string**'ler üretir.

### N-gram Probability Estimation — I am Sam

MLE with a bigram model:

$$
P(w_n \mid w_{n-1}) = \frac{C(w_{n-1}\, w_n)}{\sum_{w} C(w_{n-1}\, w)} = \frac{C(w_{n-1}\, w_n)}{C(w_{n-1})}
$$

Bir kelimeyle başlayan tüm bigram'ların toplamı o kelimenin unigram sayısına eşit olduğu için payda sadeleşir.

Training corpus (3 sentences):

```text
<s> I am Sam </s>
<s> Sam I am </s>
<s> I do not like green plums and salt </s>
```

- $P(\text{I} \mid \langle s \rangle) = \frac{2}{3} = 0.67$
- $P(\text{Sam} \mid \langle s \rangle) = \frac{1}{3} = 0.33$
- $P(\text{am} \mid \text{I}) = \frac{2}{3} = 0.67$, $P(\langle /s \rangle \mid \text{Sam}) = \frac{1}{2} = 0.5$, $P(\text{Sam} \mid \text{am}) = \frac{1}{2} = 0.5$, $P(\text{do} \mid \text{I}) = \frac{1}{3} = 0.33$ (SLP3'teki aynı örnek).

### Berkeley Restaurant Project

Bigram counts from the Berkeley Restaurant Project (9222 sentences; satır = ilk kelime, sütun = ikinci kelime):

| | i | want | to | eat | chinese | food | lunch | spend |
|---|---|---|---|---|---|---|---|---|
| **i** | 5 | 827 | 0 | 9 | 0 | 0 | 0 | 2 |
| **want** | 2 | 0 | 608 | 1 | 6 | 6 | 5 | 1 |
| **to** | 2 | 0 | 4 | 686 | 2 | 0 | 6 | 211 |
| **eat** | 0 | 0 | 2 | 0 | 16 | 2 | 42 | 0 |
| **chinese** | 1 | 0 | 0 | 0 | 0 | 82 | 1 | 0 |
| **food** | 15 | 0 | 15 | 0 | 1 | 4 | 0 | 0 |
| **lunch** | 2 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| **spend** | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

- "I want" 827 kez, "want to" 608 kez, "to eat" 686 kez.
- Raw count sadece birlikte görülme sıklığını verir; henüz olasılık değil. Tablonun çoğu 0 → sparsity.

#### Raw bigram probabilities

Normalize by unigram counts of the **first word**:

| i | want | to | eat | chinese | food | lunch | spend |
|---|---|---|---|---|---|---|---|
| 2533 | 927 | 2417 | 746 | 158 | 1093 | 341 | 278 |

$$
P(\text{want} \mid \text{I}) = \frac{C(\text{I, want})}{C(\text{I})} = \frac{827}{2533} = 0.33, \qquad
P(\text{to} \mid \text{want}) = \frac{608}{927} = 0.66
$$

| | i | want | to | eat | chinese | food | lunch | spend |
|---|---|---|---|---|---|---|---|---|
| **i** | 0.002 | 0.33 | 0 | 0.0036 | 0 | 0 | 0 | 0.00079 |
| **want** | 0.0022 | 0 | 0.66 | 0.0011 | 0.0065 | 0.0065 | 0.0054 | 0.0011 |
| **to** | 0.00083 | 0 | 0.0017 | 0.28 | 0.00083 | 0 | 0.0025 | 0.087 |
| **eat** | 0 | 0 | 0.0027 | 0 | 0.021 | 0.0027 | 0.056 | 0 |
| **chinese** | 0.0063 | 0 | 0 | 0 | 0 | 0.52 | 0.0063 | 0 |
| **food** | 0.014 | 0 | 0.014 | 0 | 0.00092 | 0.0037 | 0 | 0 |
| **lunch** | 0.0059 | 0 | 0 | 0 | 0 | 0.0029 | 0 | 0 |
| **spend** | 0.0036 | 0 | 0.0036 | 0 | 0 | 0 | 0 | 0 |

Bu bir **probability matrix**: bir kelimenin diğerini takip etme olasılığını gözlenen veriden modelliyor.

#### Sentence probability

Cümle olasılığı = içindeki bigram olasılıklarının çarpımı:

$$
P(\langle s \rangle\ \text{I want English food}\ \langle /s \rangle) =
P(\text{I} \mid \langle s \rangle) \times P(\text{want} \mid \text{I}) \times P(\text{English} \mid \text{want}) \times P(\text{food} \mid \text{English}) \times P(\langle /s \rangle \mid \text{food})
$$

SLP3'teki değerlerle (bu olasılıkların bazıları yukarıdaki 8 sütunluk tabloda yok, tam BeRP verisinden):

$$
= 0.25 \times 0.33 \times 0.0011 \times 0.5 \times 0.68 \approx 0.000031
$$

Ders slaytındaki (Week 5 Tophat) alıştırma — *"I want Chinese food"*, $P(\text{i} \mid \langle s \rangle) = 0.25$ ve $P(\langle /s \rangle \mid \text{food}) = 0.68$ verilmiş:

$$
P(\langle s \rangle\ \text{i want chinese food}\ \langle /s \rangle) = 0.25 \times 0.33 \times 0.0065 \times 0.52 \times 0.68 \approx 0.0002
$$

> Dikkat: Hiç görülmemiş tek bir bigram (MLE ile 0) bütün cümlenin olasılığını 0 yapar — smoothing'in motivasyonu (sonraki bölüm).

### Additional notes: log probabilities

- **Small word probabilities:** "the", "a", "an" gibi birkaç yaygın kelime dışında kelime olasılıkları çok küçüktür.
- **Multiplying small probabilities:** 0–1 arasındaki pek çok sayıyı çarpmak aşırı küçük sonuçlar üretir → **underflow** (bilgisayar bu kadar küçük sayıyı doğru temsil edemez).
- **Negative log probabilities:**
    - Probabilities range from 0 to 1; negative log probabilities range from 0 to $\infty$.
    - Lower cost (negative log prob) = higher probability.
    - Çarpmak yerine log'ları **toplarız**.

$$
\log(p_1 \times p_2 \times p_3 \times p_4) = \log p_1 + \log p_2 + \log p_3 + \log p_4
$$

$$
p_1 \times p_2 \times p_3 \times p_4 = \exp(\log p_1 + \log p_2 + \log p_3 + \log p_4)
$$

Bu teknik N-gram'lardan neural network'lere ve transformer'lara kadar her yerde numerical stability için kullanılır (ör. cross-entropy loss).

### N-gram LM Toolkits

- **SRILM** (SRI Language Modeling Toolkit) — SRI International Speech Technology and Research (STAR) Laboratory tarafından geliştirildi; speech recognition vb. için istatistiksel LM'ler kurmak, test etmek ve uygulamak için. <http://www.speech.sri.com/projects/srilm/>
    - Not: Notta "Stanford Research Institute" açılımı yazıyor; SRI'ın kökeni Stanford Research Institute olsa da toolkit'in adı "SRI Language Modeling Toolkit"tir.
- **KenLM** — daha hızlı ve memory-efficient; büyük ölçekli machine translation ve ASR için. <https://kheafield.com/code/kenlm/>

KenLM ile bir 5-gram modeli komut satırından eğitmek (modified Kneser-Ney smoothing kullanır):

```bash
bin/lmplz -o 5 <text >text.arpa
```

> Kaynak: [kpu/kenlm README](https://github.com/kpu/kenlm/blob/master/README.md) — kpu/kenlm, `README.md` (Estimation bölümü)

Python modülüyle bir cümlenin log10 olasılığını almak (`bos`/`eos` = `<s>`/`</s>` ekle):

```python
import kenlm
model = kenlm.Model('lm/test.arpa')
print(model.score('this is a sentence .', bos = True, eos = True))
```

> Kaynak: [kpu/kenlm README](https://github.com/kpu/kenlm/blob/master/README.md) — kpu/kenlm, `README.md` (Python module bölümü)

#### NLTK ile bigram MLE modeli

`padded_everygram_pipeline` cümleleri `<s>`/`</s>` ile doldurup 1..N gram'ları üretir:

```python
>>> text = [['a', 'b', 'c'], ['a', 'c', 'd', 'c', 'e', 'f']]
>>> from nltk.lm.preprocessing import padded_everygram_pipeline
>>> train, vocab = padded_everygram_pipeline(2, text)
>>> from nltk.lm import MLE
>>> lm = MLE(2)
>>> lm.fit(train, vocab)
>>> print(lm.vocab)
<Vocabulary with cutoff=1 unk_label='<UNK>' and 9 items>
>>> lm.counts['a']
2
>>> lm.counts[['a']]['b']
1
>>> lm.score("a")
0.15384615384615385
>>> lm.score("b", ["a"])
0.5
>>> lm.logscore("a")
-2.700439718141092
```

> Kaynak: [NLTK :: nltk.lm package](https://www.nltk.org/api/nltk.lm.html) — NLTK `nltk.lm` dokümantasyonu (doctest örnekleri birleştirilmiştir)

- `lm.score("b", ["a"])` = $P(b \mid a) = C(a\,b)/C(a) = 1/2$.
- `logscore` base-2 log döner ($\log_2 0.1538 \approx -2.70$).

### Evaluation of N-gram models

**Soru:** Trigram modeli gerçekten bigram modelinden daha mı iyi? İki geniş strateji var.

#### 1. Extrinsic evaluation

- **Ne?** Modeli gerçek bir göreve (machine translation, speech recognition, text generation) gömüp **downstream task** performansını ölçmek.
- **Nasıl?** Bigram ve trigram modellerini aynı uygulamada çalıştır, sonuçları karşılaştır.
- **Avantaj:** Gerçek kullanımdaki performansı ölçer.
- **Dezavantaj:**
    - Expensive and time-consuming.
    - Application-specific: bir uygulamada iyi olan model başka uygulamada iyi olmayabilir (genelleşmez).

#### 2. Intrinsic evaluation — Perplexity

- Directly measures performance on **word prediction**.
- Might **not correlate** with real application performance.
- **Single general metric** to use for all — modelleri karşılaştırmak kolay.
- The test data should look just like the training data for it to be meaningful — gerçekte her zaman böyle değil; test verisi eğitimde görülmemiş varyasyonlar içerir.

#### Training, dev and test sets

- Train the parameters of the model (ör. N-gram olasılıkları) on a **training set**.
- Test the performance on data we haven't seen.
- **No training on the test set:** test cümleleri eğitimdeyse görülen N-gram'lara yüksek olasılık verilir → **falsely high probability** (yapay olarak düşük perplexity).
- **Overfitting to the test set:** test setinde çok kez deneyip modeli ona göre değiştirirsen test setine overfit olursun.
- Use test sets **only once at the end**.
- **Dev sets** (development / held-out): geliştirme sırasında tuning için bunu kullan.

#### Choosing training data

- If task-specific, use a training corpus with a **similar genre** to your task.
    - Legal veya medical ise çok sayıda alan-spesifik doküman gerekir.
- Make sure to cover different kinds of **dialects and speakers/authors** → model daha robust ve kapsayıcı olur.
    - Example: **African-American Vernacular English (AAVE)** — African American'lar (ve başkaları) tarafından kullanılan pek çok varyeteden biri; kendine özgü gramer özellikleri var.
    - Yakın gelecek zamanı işaretleyen yardımcı fiil **"finna"**: *"My phone finna die."*

### Perplexity

- Tahmin edilen olasılık ile gerçek olasılık arasındaki fark ne?
- Model test setinde ne kadar **"şaşırıyor"** (surprised)?
- **Lower perplexity = better model.**
- Ham olasılık test setinin uzunluğuna bağlı: metin uzadıkça olasılık küçülür → kelime sayısına göre normalize ederiz.
- **Perplexity is the inverse probability of the test set, normalized by the number of words:**

$$
PP(W) = P(w_1 w_2 \ldots w_N)^{-\frac{1}{N}} = \sqrt[N]{\frac{1}{P(w_1 w_2 \ldots w_N)}}
$$

Chain rule ve bigram varsayımıyla:

$$
PP(W) = \sqrt[N]{\prod_{i=1}^{N} \frac{1}{P(w_i \mid w_{i-1})}}
$$

- $N$: test setindeki token sayısı (`</s>` dahil, `<s>` hariç sayılır — SLP3).
- Olasılığı maksimize etmek = perplexity'yi minimize etmek.
- Sezgi: perplexity, modelin her adımda ortalama kaç eşit olasılıklı seçenek arasında "kararsız kaldığı"dır (**weighted average branching factor**). Örneğin 10 rakamı rastgele (her biri 1/10) üreten bir dilde perplexity = 10.
- Log ile hesap: $PP(W) = \exp\left(-\frac{1}{N}\sum_{i} \ln P(w_i \mid w_{i-1})\right)$ — yani perplexity = $2^{H}$ ($H$: bit cinsinden cross-entropy).

**Example — Wall Street Journal** (training 38 million words, test 1.5 million words):

| N-gram order | Unigram | Bigram | Trigram |
|---|---|---|---|
| Perplexity | 962 | 170 | 109 |

Trigram en düşük perplexity'ye sahip → en iyi model (bu veri için). (Notta "in a bigram language model" yazıyor; tablo aslında unigram/bigram/trigram modellerinin karşılaştırması.)

NLTK ile perplexity (yukarıdaki bigram MLE modeli üzerinde):

```python
>>> test = [('a', 'b'), ('c', 'd')]
>>> lm.entropy(test)
1.292481250360578
>>> lm.perplexity(test)
2.449489742783178
```

> Kaynak: [NLTK :: nltk.lm package](https://www.nltk.org/api/nltk.lm.html) — NLTK `nltk.lm` dokümantasyonu

- $2^{1.2925} \approx 2.449$ → perplexity = $2^{\text{entropy}}$.
- MLE modelinde test setinde görülmemiş bir bigram varsa olasılık 0 olur ve perplexity sonsuz çıkar → smoothing gerekir.

### Shannon's Method — generating sentences

Bir kelime dizisinin olasılığını hesaplamak güzel, ama bu modellerle **cümle üretmek** daha eğlenceli. Using a language model, we can generate sentences with the estimated probabilities (Shannon 1948; Miller & Selfridge 1950).

1. Start with a random bigram for the sentence start according to its probability: $(\langle s \rangle, w)$.
2. Then generate the next word by sampling: $(w, x)$.
3. Continue until we sample the sentence ender: $(y, \langle /s \rangle)$.
4. String the words together.

```text
<s> I
    I want
      want to
           to eat
              eat Chinese
                  Chinese food
                          food </s>
→ I want to eat Chinese food
```

NLTK'de `generate` bu sampling'i yapar:

```python
>>> lm.generate(5, random_seed=3)
['<s>', 'a', 'b', 'c', 'd']
>>> lm.generate(5, text_seed=['c'], random_seed=3)
['</s>', 'c', 'd', 'c', 'd']
```

> Kaynak: [NLTK :: nltk.lm package](https://www.nltk.org/api/nltk.lm.html) — NLTK `nltk.lm` dokümantasyonu

#### Approximating Shakespeare

![Shakespeare corpus'u üzerinde eğitilmiş 1-, 2-, 3- ve 4-gram modellerden rastgele üretilmiş cümleler](../../../NLP/fig/nlpA_shakespeare_ngrams.png)

- **1-gram:** Neredeyse anlamsız; her kelime bağımsız seçiliyor. *"To him swallowed confess hear both."*
- **2-gram:** Biraz daha tutarlı, bazı ifadeler anlamlı ama akış yok. *"Why dost stand forth thy canopy, forsooth; he is this palpable hit."*
- **3-gram:** Yapılandırılmış İngilizceye benzemeye başlıyor, geçişler hâlâ tuhaf. *"Fly, and will rid me these news of price."*
- **4-gram:** Gerçek Shakespeare gibi görünüyor. *"King Henry. What! I will go seek the traitor Gloucester."*

**Shakespeare as corpus:**

- $N = 884{,}647$ tokens, $V = 29{,}066$ word types.
- Shakespeare produced **300,000 bigram types** out of $V^2 \approx 844$ million possible bigrams.
- So **99.96%** of the possible bigrams were never seen (zero entries in the table).
- Sparsity is even worse for 4-grams. **Bu yüzden 4-gram sampling'imiz gerçek Shakespeare üretti:** belli bir 3 kelimelik bağlamdan sonra corpus'ta genellikle tek bir devam görülmüş, model de onu aynen kopyalıyor (training data'ya overfit / ezber). Yani 4-gram'ın "çok iyi" görünmesi aslında genelleme değil, ezber.

#### Wall Street Journal

![WSJ üzerinde eğitilmiş 1-, 2-, 3-gram modellerden üretilmiş cümleler](../../../NLP/fig/nlpA_wsj_ngrams.png)

- **1-gram:** *"Months the my and issue of year foreign new exchange's september were recession …"* — bağlamsız, rastgele dizilmiş kelimeler.
- **2-gram:** *"Last December through the way to preserve the Hudson corporation N. B. E. C. Taylor …"* — biraz daha tutarlı ama tam bağlam yok.
- **3-gram:** *"They also point to ninety nine point six billion dollars from two hundred four oh six three percent of the rates of interest stores as Mexico and Brazil on market conditions"* — daha mantıklı ilişkiler, ama long-distance dependency yok.
- Shakespeare ve WSJ çıktılarının hiç örtüşmemesi şunu gösterir: **N-gram modeli eğitildiği corpus'un genre'ına çok bağımlıdır.**

#### Guess the author

1. *"They also point to ninety nine point six billion dollars …"* → ekonomi terimleri; **WSJ** üzerinde eğitilmiş trigram modelinin çıktısı (yukarıdaki tablo).
2. *"This shall forbid it should be branded, if renown made it empty."* → eski, resmî İngilizce; **Shakespeare** üzerinde eğitilmiş trigram çıktısı.
3. *"You are uniformly charming!" cried he, with a smile of associating and now and then I bowed and they perceived a chaise and four to wish for.* → sohbet havası, nazik sosyal ilişkiler; **Jane Austen** tarzı (Austen romanları üzerinde eğitilmiş bir n-gram modelinin üretimi).

Amaç: üslup ve içerikten hangi corpus'tan geldiğini tahmin etmek — üçü de gerçek yazar değil, ilgili yazarın metinleriyle eğitilmiş modellerin ürettiği cümleler.

### Learning goals (Week 4) — revisited

1. Describe language models — sonraki kelimeye/cümleye olasılık veren modeller.
2. Calculate word-level, sentence-level prediction probabilities — MLE, chain rule, bigram çarpımı.
3. Define N-gram models — Markov / N-gram independence assumption.
4. Evaluate N-gram models — extrinsic vs. intrinsic, perplexity.

### Sık yapılan hatalar / sınav tuzakları

- Bigram MLE'de payda **ilk kelimenin** unigram sayısıdır: $P(\text{want} \mid \text{I}) = C(\text{I want})/C(\text{I})$, $C(\text{want})$ değil.
- `<s>` ve `</s>`'ı unutmak: cümle olasılığında $P(w_1 \mid \langle s \rangle)$ ve $P(\langle /s \rangle \mid w_n)$ çarpanları da var.
- Perplexity ↓ = model ↑. Olasılık ile ters orantılı; ayrıca **aynı vocabulary** ile hesaplanmamış iki modelin perplexity'si karşılaştırılamaz.
- Perplexity düşük diye downstream task'ta daha iyi olacağı garanti değil (intrinsic ≠ extrinsic).
- Test setini eğitimde kullanmak ya da test setine bakarak tekrar tekrar tuning yapmak → yanıltıcı derecede düşük perplexity. Tuning için dev set.
- 4-gram'ın "Shakespeare gibi" üretmesi başarı değil; sparsity yüzünden ezber.
- Log uzayında çalışırken olasılıklar toplanır, çarpılmaz; $\log 0$ tanımsız.

### Endüstride

- **KenLM** hâlâ ASR (ör. CTC decoder'larda shallow fusion: `pyctcdecode`, NVIDIA NeMo) ve MT pipeline'larında, ayrıca büyük web corpus'larının kalite filtrelemesinde (ör. CCNet, perplexity tabanlı filtreleme) kullanılıyor.
- **Perplexity**, LLM'lerin pre-training sırasında da temel intrinsic metriği (validation loss = log perplexity). Hugging Face `evaluate` kütüphanesinde `perplexity` metriği var.
- N-gram modeller hızlı ve yorumlanabilir baseline'lar: klavye autocomplete, spell correction (noisy channel), dil tespiti (character n-gram).

### Pratik

1. **(Week 5 Tophat)** Berkeley Restaurant bigram olasılıklarıyla *"I want Chinese food"* cümlesinin olasılığını hesapla. $P(\text{i} \mid \langle s \rangle) = 0.25$, $P(\langle /s \rangle \mid \text{food}) = 0.68$.
    - **Cevap:** $0.25 \times 0.33 \times 0.0065 \times 0.52 \times 0.68 \approx 0.0002$.
2. **(Week 5 Tophat)** *"The weather you feel at Sabancı University campus is …"* — cümlenin tamamına bakınca en iyi sonraki kelime nedir; sadece son 4 kelimeye bakınca (5-gram) ne olur?
    - **Cevap (tartışma):** Bütün cümleyle "weather"a uygun bir kelime (ör. "windy", "rainy") beklenir; 5-gram sadece "Sabancı University campus is"i görür ve "weather" bağlamını kaybeder → "beautiful", "large" gibi kampüsü niteleyen kelimeler daha olası çıkar (long-distance dependency).
3. I am Sam corpus'unda $P(\text{am} \mid \text{I})$, $P(\text{Sam} \mid \text{am})$, $P(\langle /s \rangle \mid \text{Sam})$ nedir?
    - **Cevap:** $2/3$, $1/2$, $1/2$.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 3: N-gram Language Models. <https://web.stanford.edu/~jurafsky/slp3/>
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 1: Introduction. <https://web.stanford.edu/~jurafsky/slp3/1.pdf>
- Shannon, C. E. (1948). A Mathematical Theory of Communication. *Bell System Technical Journal* 27(3), 379–423. <https://doi.org/10.1002/j.1538-7305.1948.tb01338.x>
- Stolcke, A. (2002). SRILM — An Extensible Language Modeling Toolkit. *ICSLP 2002*. <https://www.isca-archive.org/icslp_2002/stolcke02_icslp.html>
- Heafield, K. (2011). KenLM: Faster and Smaller Language Model Queries. *WMT 2011*. <https://aclanthology.org/W11-2123/>
- NLTK `nltk.lm` dokümantasyonu: <https://www.nltk.org/api/nltk.lm.html>
- KenLM: <https://github.com/kpu/kenlm>
