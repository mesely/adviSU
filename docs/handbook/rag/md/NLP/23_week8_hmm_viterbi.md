---
course: NLP
course_title: "Natural Language Processing"
title: "Week 8 — Hidden Markov Models (HMMs) and the Viterbi Algorithm"
language: tr
source: NLP/23_week8_hmm_viterbi.md
covers:
  - "HMM'in sequence labeling algoritması olarak tanımı; Markov property ve Markov chain'ler (hava durumu ve bigram örnekleri)."
  - "HMM'in formal tanımı ($Q, A, B, \\pi, O$) ve iki Markov varsayımı; Eisner'in ice-cream örneği."
  - "POS tagging için $A$ ve $B$ olasılıklarının MLE ile (WSJ corpus) tahmini."
  - "HMM'in üç kullanımı (Rabiner, 1989): Likelihood (Forward), Decoding (Viterbi), Learning (Forward-Backward / Baum-Welch)."
  - "NLTK `HiddenMarkovModelTrainer` ve sıfırdan NumPy ile Forward + Viterbi kodu."
sections:
  - {line: 45, title: "Hidden Markov Models — genel bakış"}
  - {line: 70, title: "Markov Assumption"}
  - {line: 130, title: "Hidden Markov Models"}
  - {line: 178, title: "Predict the weather from ice cream! (Eisner, 2002)"}
  - {line: 211, title: "HMMs with POS tags"}
  - {line: 261, title: "Decoding"}
  - {line: 280, title: "Viterbi Algorithm"}
  - {line: 351, title: "Three uses of HMMs (Rabiner, 1989)"}
  - {line: 359, title: "1. Likelihood computation: the Forward algorithm"}
  - {line: 432, title: "3. Learning: the Forward-Backward (Baum-Welch) algorithm"}
  - {line: 507, title: "Applications of HMMs"}
  - {line: 516, title: "HMM in code"}
  - {line: 648, title: "Summary (Week 8 — HMM)"}
  - {line: 657, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 668, title: "Endüstride"}
  - {line: 674, title: "Pratik"}
  - {line: 688, title: "Kaynaklar"}
---

## Week 8 — Hidden Markov Models (HMMs) and the Viterbi Algorithm

**Bu bölümde:**

- HMM'in sequence labeling algoritması olarak tanımı; Markov property ve Markov chain'ler (hava durumu ve bigram örnekleri).
- HMM'in formal tanımı ($Q, A, B, \pi, O$) ve iki Markov varsayımı; Eisner'in ice-cream örneği.
- POS tagging için $A$ ve $B$ olasılıklarının MLE ile (WSJ corpus) tahmini.
- HMM'in üç kullanımı (Rabiner, 1989): Likelihood (Forward), Decoding (Viterbi), Learning (Forward-Backward / Baum-Welch).
- NLTK `HiddenMarkovModelTrainer` ve sıfırdan NumPy ile Forward + Viterbi kodu.

**Learning goals (Week 8):** (1) Describe Hidden Markov Models, (2) calculate most probable states given observations in HMMs, (3) apply HMMs to part-of-speech tagging.

### Hidden Markov Models — genel bakış

- **Sequence labeling algorithm:** HMMs are used to assign a label to each unit (word, token, or observation) in a sequence.
- **Input:** a sequence of observations (e.g., words in a sentence).
- **Output:** a sequence of labels **of the same length** (e.g., POS tags or BIO tags).
- **Probabilistic nature:** HMMs compute a probability distribution over all possible label sequences and select the most likely one.

Örnek (observation → label):

| | $x_1$ | $x_2$ | $x_3$ | $x_4$ | $x_5$ |
|---|---|---|---|---|---|
| Observations | Janet | will | back | the | bill |
| Labels ($y_i$) | NOUN | AUX | VERB | DET | NOUN |

- HMM her observation'a, olasılıklara dayanarak bir label (ör. POS tag) atar.
- **Key assumption (Markov property):** bir label'ın olasılığı sadece **önceki label**'a bağlıdır; observation ise sadece **kendi label**'ına bağlıdır. Bu, hesaplamayı ciddi şekilde sadeleştirir.

#### Why use HMMs?

- **Probabilistic framework:** HMMs calculate the most likely sequence of labels given the observed data, so results are robust even when some parts of the sequence are ambiguous.
- **Applications:**
    - **POS tagging:** assigning grammatical labels to words.
    - **NER:** labeling named entities in text (BIO tags).
    - **Speech recognition:** mapping audio signals to phonemes or words.

### Markov Assumption

#### Markov property

- **Definition:** in a Markov process, the future state depends only on the current state and is independent of all past states.
    - **Memoryless:** sistem geçmiş durumları "unutur"; bir sonraki durumun olasılığı sadece şimdiki duruma bağlıdır.
- **Mathematical representation** (state variables $q_1 \dots q_i$):

$$
P(q_i = a \mid q_1 \dots q_{i-1}) = P(q_i = a \mid q_{i-1})
$$

- Bu varsayım hesaplama karmaşıklığını büyük ölçüde azaltır. Aynı varsayımı HMM'lerde de kullanıyoruz; HMM, Markov property'yi **observation**'ları modele ekleyerek genişletir.

#### Markov chains

- **What it models:** probabilities of sequences of random states — states can be words, tags, or any other representation (weather gibi).

![Hava durumu Markov chain'i (HOT, COLD, WARM) — J&M Figure A.1a](../../../NLP/fig/nlpB_markov_weather.png)

- Yarının hava durumu tahmini **sadece bugünün** havasına bağlı, önceki günlere değil.
- **Starting distribution** gerekir: HOT, COLD veya WARM ile başlama olasılıkları.

![Bigram language model olarak Markov chain (uniformly, are, charming) — J&M Figure A.1b](../../../NLP/fig/nlpB_markov_bigram.png)

- Bu Markov chain bir **bigram language model**'ini temsil eder: edge'ler $P(w_{i+1} \mid w_i)$ olasılıklarıdır.
    - States: kelimeler (*uniformly, are, charming*); transitions: bir kelimeden sonrakine geçiş olasılıkları.
    - Örnek geçişler: $P(\text{are} \mid \text{uniformly}) = 0.4$, $P(\text{charming} \mid \text{are}) = 0.2$, $P(\text{charming} \mid \text{charming}) = 0.2$.
- **Key feature:** sadece bigram olasılıkları (şimdiki kelime → sonraki kelime) kullanılır; bu Markov property ile tutarlı.

#### Markov zincirleri — resmi tanım

1. **Durumlar kümesi** $Q = q_1 q_2 \dots q_N$: sistemin alabileceği tüm olası durumların sonlu kümesi. Örnek: $Q = \{\text{HOT}, \text{COLD}, \text{WARM}\}$.
2. **Geçiş olasılık matrisi** $A$: her $a_{ij}$ elemanı, durum $q_i$'den $q_j$'ye geçiş olasılığıdır.
    - $a_{ij} = P(q_j \mid q_i)$; her satırın toplamı 1: $\sum_j a_{ij} = 1$.
    - Matrisin satırları şu anki durumu, sütunları bir sonraki olası durumu gösterir. Örnek: HOT'ta kalma olasılığı 0.6, HOT'tan COLD'a geçiş 0.1.
3. **Başlangıç olasılık dağılımı** $\pi = \pi_1 \pi_2 \dots \pi_N$: her durumdan başlama olasılığı.
    - $\pi_i = P(q_1 = i)$ ve $\sum_i \pi_i = 1$.

Bir durum dizisinin olasılığı:

$$
P(q_1, q_2, \dots, q_T) = \pi_{q_1} \prod_{t=2}^{T} a_{q_{t-1} q_t}
$$

#### Exercise — Markov chain olasılıkları

- Başlangıç dağılımı: HOT = 0.1, COLD = 0.7, WARM = 0.2 (sıra: HOT, COLD, WARM).
- **A. HOT HOT HOT HOT:** HOT ile başla ($0.1$), HOT → HOT ($0.6$) üç kez:

$$
P(\text{HOT HOT HOT HOT}) = 0.1 \times 0.6 \times 0.6 \times 0.6 = 0.0216
$$

- **B. COLD HOT COLD HOT:** COLD ile başla ($0.7$), COLD → HOT ($0.1$), HOT → COLD ($0.1$), COLD → HOT ($0.1$):

$$
P(\text{COLD HOT COLD HOT}) = 0.7 \times 0.1 \times 0.1 \times 0.1 = 0.0007
$$

### Hidden Markov Models

#### Hidden?

- "Hidden", dizide **doğrudan gözlenemeyen** olayları/durumları ifade eder; bu gizli durumlar gözlenen olaylardan **çıkarılır (infer)**.
- Markov chain'ler gözlenebilir olayların dizisinin olasılığını hesaplar. HMM ise hem şunları modeller:
    - **Observed events:** veride görünenler (cümledeki kelimeler).
    - **Hidden events:** çıkarılması gerekenler (kelimelerin POS tag'leri).
- Örnek: *Janet will back the bill* — kelimeler gözlenir; POS tag'leri (NOUN AUX VERB DET NOUN) metinde açıkça yoktur, HMM ile çıkarılır.
- **Why use HMMs?** Gözlenen diziden (kelimeler) gizli durumları (POS tag'leri) tahmin etmek için.

#### HMMs formally

1. **A set of states** $Q = q_1 q_2 \dots q_N$ — sistemin bulunabileceği durumlar; bunlar **gizli**, doğrudan gözlenemez.
    - Örnek: Sunny ($q_1$) ve Rainy ($q_2$) gizli hava durumları.
2. **Transition probability matrix** $A$ — $a_{ij}$, $i$ durumundan $j$ durumuna geçme olasılığı; her satır 1'e toplanır.
    - Örnek: $a_{11} = 0.8,\ a_{12} = 0.2,\ a_{21} = 0.4,\ a_{22} = 0.6$.
3. **Observation likelihoods (emission probabilities)** $B = b_i(o_t)$ — $o_t$ gözleminin $q_i$ durumundan üretilme olasılığı. Gizli durumları gözlenenlere bağlar.
    - Örnek: $b_1(\text{bright sunlight}) = 0.9$ (Sunny ise %90 parlak güneş), $b_2(\text{bright sunlight}) = 0.3$ (Rainy ise sadece %30).
4. **Initial probability distribution** $\pi = \pi_1 \dots \pi_N$ — her durumdan başlama olasılığı.
    - Örnek: $\pi_1 = 0.6$ (Sunny), $\pi_2 = 0.4$ (Rainy).
5. **Input sequence of observations** $O = o_1 o_2 \dots o_T$ — $T$ zaman adımı boyunca gözlenenler; her biri vocabulary $V$'den çekilir.
    - Örnek: $V = \{\text{bright sunlight}, \text{cloudy}, \text{raindrops}\}$, $O = \{\text{bright sunlight}, \text{cloudy}, \text{raindrops}, \text{cloudy}, \text{bright sunlight}\}$.

Kısaca model $\lambda = (A, B, \pi)$ ile gösterilir (slaytlarda $\lambda = (A, B)$; $\pi$ çoğu zaman $A$'nın "start" satırı olarak düşünülür).

![HMM'de POS state'leri (VB, MD, NN), transition $a_{ij}$ ve her state'in emission dağılımı $B_i$ — J&M Figure 17.9](../../../NLP/fig/nlpB_hmm_pos_states.png)

#### Markov assumptions (two independence assumptions)

Bu iki varsayım HMM'i hesaplanabilir kılar:

1. **State dependency (Markov assumption):** bir state sadece bir önceki state'e bağlıdır.

$$
P(q_i \mid q_1, \dots, q_{i-1}) = P(q_i \mid q_{i-1})
$$

- Bugünün havası sadece dünün havasına bağlı, iki gün öncesine değil.

2. **Output independence (observation dependency):** bir observation'ın olasılığı sadece onu üreten state'e bağlıdır; diğer state ve observation'lara bağlı değildir.

$$
P(o_i \mid q_1, \dots, q_T, o_1, \dots, o_T) = P(o_i \mid q_i)
$$

- State Sunny ise "bright sunlight" gözlemi, önceki günün bulutlu ya da yağmurlu olmasından bağımsızdır.

### Predict the weather from ice cream! (Eisner, 2002)

- **Scenario:** 2799 yılında bir climatologist küresel ısınmanın tarihini çalışıyor. 2020 yazının hava kayıtlarına ulaşamıyor ama bir **günlük** buluyor.
- Günlükte hava durumu yok; sadece sahibinin **her gün kaç dondurma yediği** yazıyor.
- **Observations** $O$: günlük dondurma sayıları, ör. $O = \{3, 2, 1, 3, 2\}$.
- **Hidden states** $Q$: HOT (daha çok dondurma) ve COLD (daha az dondurma).
- **Görev:** $O$ verildiğinde gizli hava durumu dizisi $Q$'yu tahmin et.

![Ice-cream HMM: COLD/HOT state'leri, transition'lar, emission'lar $B_1, B_2$ ve $\pi = [.2, .8]$ — J&M Figure A.2](../../../NLP/fig/nlpB_icecream_hmm.png)

Parametreler (figürden):

| | $\pi$ | → HOT | → COLD | $P(1 \mid \cdot)$ | $P(2 \mid \cdot)$ | $P(3 \mid \cdot)$ |
|---|---|---|---|---|---|---|
| HOT | 0.8 | 0.6 | 0.4 | 0.2 | 0.4 | 0.4 |
| COLD | 0.2 | 0.5 | 0.5 | 0.5 | 0.4 | 0.1 |

**Örnek (slayt):** gözlem *1 3 1* — en olası hava dizisi nedir? Tüm $2^3$ dizinin olasılığını hesaplayıp karşılaştırabiliriz (her parantez = transition × emission):

- CHC: $(0.2 \times 0.5) \times (0.5 \times 0.4) \times (0.4 \times 0.5) = 0.004$
- HCH: $(0.8 \times 0.2) \times (0.4 \times 0.1) \times (0.5 \times 0.2) = 0.00064$

**Örnek (Week 9 başı, HMM Example):** gözlem *(1, 3)* için en olası durum? (Slayttaki $P(1,3 \mid HH)$ yazımı aslında **joint** $P(1,3,HH)$'dir.)

| Dizi | Hesap | Sonuç |
|---|---|---|
| H H | $0.8 \times 0.2 \times 0.6 \times 0.4$ | **0.0384** |
| C H | $0.2 \times 0.5 \times 0.5 \times 0.4$ | 0.02 |
| H C | $0.8 \times 0.2 \times 0.4 \times 0.1$ | 0.0064 |
| C C | $0.2 \times 0.5 \times 0.5 \times 0.1$ | 0.005 |

→ En olası dizi **HOT HOT**.

### HMMs with POS tags

#### Problem definition

- Bir kelime dizisi (observations) verildiğinde **en olası POS tag dizisini** bul.
- Örnek: *The cat runs* → DET NOUN VERB. Zorluk bu tag'leri doğru tahmin etmek.

#### What do we need?

- **A (transition probabilities):** bir POS tag'inden diğerine geçme olasılıkları. Örnek: DET → NOUN.
- **B (observation/emission probabilities):** bir tag verildiğinde bir kelimeyi görme olasılığı. Örnek: NOUN verildiğinde *cat*.

#### How to estimate A and B? — MLE: count them!

- **Maximum Likelihood Estimation:** etiketli eğitim verisinde (tagged corpus) sayarak tahmin edilir.
    - $A$ için: NOUN'un DET'ten sonra kaç kez geldiğini say, DET'in toplam sayısına böl.
    - $B$ için: *cat*'in kaç kez NOUN olarak etiketlendiğini say, NOUN'un toplam sayısına böl.
- Not: MLE, kelimeleri zaten POS etiketli olan bir **labeled training data** gerektirir (burada tagged Wall Street Journal corpus).

#### A — Transition probabilities

$$
P(t_i \mid t_{i-1}) = \frac{C(t_{i-1}, t_i)}{C(t_{i-1})}
$$

- $C(t_{i-1}, t_i)$: corpus'ta $t_{i-1}$'in hemen ardından $t_i$ gelme sayısı; $C(t_{i-1})$: $t_{i-1}$'in toplam sayısı.
- **Örnek — modal → base verb:** modal verbs (*will, might*) genelde base verb'lerle takip edilir (*will race, will sleep*), yani MD → VB olasılığı yüksek olmalı.
- WSJ corpus'ta MD 13,124 kez geçiyor; bunların 10,471'inde ardından VB geliyor:

$$
P(\text{VB} \mid \text{MD}) = \frac{C(\text{MD}, \text{VB})}{C(\text{MD})} = \frac{10471}{13124} = 0.80
$$

- Yani bir modal verb'ün ardından base verb gelme olasılığı %80.

#### B — Observation probabilities

$$
P(w_i \mid t_i) = \frac{C(t_i, w_i)}{C(t_i)}
$$

- $C(t_i, w_i)$: $w_i$ kelimesinin $t_i$ tag'iyle kaç kez geçtiği; $C(t_i)$: $t_i$'nin toplam sayısı.
- WSJ'de MD'nin 13,124 geçişinin 4,046'sında kelime *will*:

$$
P(\text{will} \mid \text{MD}) = \frac{C(\text{MD}, \text{will})}{C(\text{MD})} = \frac{4046}{13124} = 0.31
$$

- Dikkat: bu "*will* görüldüğünde MD olma olasılığı" değil; "MD olduğunda kelimenin *will* olma olasılığı" (likelihood). HMM **generative** bir modeldir.

### Decoding

- **Verilenler:** bir observation dizisi $O$ ve bir HMM modeli $\lambda = (A, B)$.
- **Hedef:** en olası hidden state dizisi $Q$'yu bulmak.
- **POS tagging için:** kelime dizisi $w_1^n$ verildiğinde en olası tag dizisi $\hat{t}_1^n$'i seç.

$$
\hat{t}_{1:n} = \underset{t_{1:n}}{\operatorname{argmax}}\ P(t_{1:n} \mid w_{1:n})
= \underset{t_{1:n}}{\operatorname{argmax}}\ \frac{P(w_{1:n} \mid t_{1:n})\, P(t_{1:n})}{P(w_{1:n})}
= \underset{t_{1:n}}{\operatorname{argmax}}\ P(w_{1:n} \mid t_{1:n})\, P(t_{1:n})
$$

- Payda $P(w_{1:n})$ tüm tag dizileri için aynı olduğundan argmax'ı değiştirmez, atılır.
- İki Markov varsayımı uygulanınca (**after simplifying assumptions**):

$$
\hat{t}_{1:n} \approx \underset{t_{1:n}}{\operatorname{argmax}} \prod_{i=1}^{n} \underbrace{P(w_i \mid t_i)}_{\text{emission}}\ \underbrace{P(t_i \mid t_{i-1})}_{\text{transition}}
$$

### Viterbi Algorithm

- **Hatırlatma:** edit distance'ı hesaplarken kullandığımız algoritma **dynamic programming** kullanıyordu. Viterbi de aynı şekilde dynamic programming kullanır.
- **Hedef:** tüm olası tag dizilerini üretip olasılıklarını karşılaştırmak yerine ($N^T$ dizi!) Viterbi ile en olası tag dizisini bulmak.
- **Nasıl çalışır?**
    - **Tabular memoization:** her ara sonucu bir tabloya (trellis) kaydeder, sonra tekrar kullanır.
    - **Backpointers:** her hücrede en iyi yolun nereden geldiğini işaretler; en yüksek olasılık bulununca bu pointer'ları geriye izleyerek (backtrace) **most probable path** oluşturulur.

Viterbi recursion ($v_t(j)$ = $t$ anında $j$ state'inde biten en olası yolun olasılığı):

$$
\begin{aligned}
v_1(j) &= \pi_j\, b_j(o_1) \\
v_t(j) &= \max_{i=1}^{N}\ v_{t-1}(i)\, a_{ij}\, b_j(o_t) \\
bt_t(j) &= \underset{i=1}{\overset{N}{\operatorname{argmax}}}\ v_{t-1}(i)\, a_{ij}\, b_j(o_t) \\
P^* &= \max_{i=1}^{N}\ v_T(i)
\end{aligned}
$$

- Forward algoritmasıyla aynı yapı; tek fark **toplam ($\sum$) yerine max** alınması ve backpointer tutulması.
- **Karmaşıklık:** $O(N^2 T)$ zaman, $O(NT)$ bellek ($N$ = state sayısı, $T$ = dizi uzunluğu).

#### Transition probabilities from the WSJ corpus

![WSJ corpus'tan tag transition olasılıkları $P(t_i \mid t_{i-1})$; ilk satır $\langle s \rangle$ = başlangıç — J&M Figure 17.11](../../../NLP/fig/nlpB_wsj_transition.png)

Tablo, her POS tag'inden (DT, VB, NN, ...) diğerine geçişin ne kadar olası olduğunu gösterir; metnin dil bilgisel yapısını anlamamıza yardımcı olur:

- **NNP veya DT ile başlamak** olasıdır: $P(\text{NNP} \mid \langle s \rangle) = 0.2767$.
- **MD**'ler (ör. *can*) çoğunlukla **VB** (ör. *run*) ile takip edilir: $P(\text{VB} \mid \text{MD}) = 0.7968$.
- NN'den önce çoğunlukla **JJ ve DT** gelir: $P(\text{NN} \mid \text{DT}) = 0.4509$.

#### Exercise — tag dizisi olasılığı

- *This is a simple sentence* için tag dizisi $\langle s \rangle$ DT VB DT JJ NN'in olasılığını hesapla (sadece transition'lar):

$$
0.2026 \times 0.0002 \times 0.2231 \times 0.2157 \times 0.4509 \approx 8.8 \times 10^{-7}
$$

- Çok küçük → **log** alınır: $\log_{10}(8.8 \times 10^{-7}) \approx -6.06$.
- Pratikte Viterbi de **log-space**'te çalışır: çarpımlar toplama döner, underflow olmaz (NLTK kodu da aşağıda log olasılıklarla çalışıyor).
- Not: *is* aslında VBZ'dir; slayt tabloda VBZ olmadığı için VB kullanıyor.

#### Exercise — *Janet will back the bill*

- Doğru etiketleme: *Janet/NNP will/MD back/VB the/DT bill/NN*. Bunu WSJ corpus'tan hesaplanmış bir HMM ile bulmaya çalışalım.

![Janet will back the bill — her kelimenin olası tag'leri (lattice); doğru yol vurgulu — J&M Figure 17.10](../../../NLP/fig/nlpB_janet_lattice.png)

B — observation probabilities (WSJ):

![WSJ'den emission olasılıkları $P(w \mid t)$ (Janet, will, back, the, bill) — J&M Figure 17.12](../../../NLP/fig/nlpB_wsj_emission.png)

Doğru dizinin joint olasılığı (transition × emission, her kelime için):

$$
\begin{aligned}
P &= \underbrace{.2767 \times .000032}_{\text{Janet/NNP}} \times \underbrace{.0110 \times .308}_{\text{will/MD}} \times \underbrace{.7968 \times .000672}_{\text{back/VB}} \times \underbrace{.2231 \times .506}_{\text{the/DT}} \times \underbrace{.4509 \times .002337}_{\text{bill/NN}} \\
&\approx 1.9 \times 10^{-15} \quad (\log_{10} P \approx -14.7)
\end{aligned}
$$

Viterbi trellis'i (ilk iki sütun dolu):

![Janet will back the bill için Viterbi trellis: $v_1(\text{NNP}) = .28 \times .000032$, $v_2(\text{MD}) = \max \times .308$ ve backtrace — J&M Figure 17.13](../../../NLP/fig/nlpB_viterbi_trellis.png)

- İlk sütun: $v_1(j) = P(j \mid \text{start}) \times P(\text{Janet} \mid j)$. *Janet* sadece NNP olarak görüldüğü için diğer hücreler 0.
- İkinci sütun: $v_2(\text{MD}) = \max_i v_1(i)\, P(\text{MD} \mid i) \times P(\text{will} \mid \text{MD})$; tek sıfırdan farklı yol NNP'den gelir.
- Sona gelince en büyük $v_T$ seçilir ve backpointer'lar takip edilir.

### Three uses of HMMs (Rabiner, 1989)

| Problem | Soru | Algoritma | Karmaşıklık |
|---|---|---|---|
| **1. Likelihood** | $O$ ve $\lambda$ verildiğinde $P(O \mid \lambda)$? | Forward | $O(N^2 T)$ |
| **2. Decoding** | $O$ ve $\lambda$ verildiğinde en iyi gizli dizi $Q$? | Viterbi | $O(N^2 T)$ |
| **3. Learning** | $O$ ve state kümesi verildiğinde $A$, $B$'yi öğren | Forward-Backward (Baum-Welch, EM) | iterasyon başına $O(N^2 T)$ |

### 1. Likelihood computation: the Forward algorithm

- **Likelihood:** verilen bir observation dizisinin belirli bir HMM modeli altındaki olasılığı.
- **Örnek:** ice-cream HMM'inde günlükte *3 1 3* görme olasılığı nedir?
- **Sorun:** gizli state'lere erişimimiz yok; bu hesaplamayı zorlaştırır.
- **Çözüm:** Forward algoritması tüm olası gizli dizileri (verimli şekilde) dolaşarak toplam olasılığı hesaplar.

#### Observation probability given states

- Önce gizli state'leri **bildiğimizi** varsayalım: *3 1 3* ve *hot hot cold* ise $P(3\,1\,3 \mid \text{hot hot cold})$?
- Her state tek bir observation üretir ve Markov varsayımına göre observation sadece kendi state'ine bağlıdır:

$$
P(O \mid Q) = \prod_{i=1}^{T} P(o_i \mid q_i)
\quad\Rightarrow\quad
P(3\,1\,3 \mid \text{hot hot cold}) = P(3 \mid \text{hot}) \times P(1 \mid \text{hot}) \times P(3 \mid \text{cold})
$$

#### The state probability

- $P(O \mid Q)$'yu bulduk; ama bu gizli state dizisinin **kendisinin ortaya çıkma olasılığını** da hesaba katmalıyız:

$$
P(Q) = \prod_{i=1}^{T} P(q_i \mid q_{i-1}) \qquad (q_0 = \text{start})
$$

#### The joint probability — state and observation

$$
P(O, Q) = P(O \mid Q) \times P(Q) = \prod_{i=1}^{T} P(o_i \mid q_i) \times \prod_{i=1}^{T} P(q_i \mid q_{i-1})
$$

![*3 1 3* ve *hot hot cold* için joint olasılığın hesaplanan kısımları: transition'lar (.6, .4) ve emission'lar (.4, .2, .1) — J&M Figure A.4](../../../NLP/fig/nlpB_hot_hot_cold.png)

Örnek — *3 1 3* ve *hot hot cold*:

- **Observation probability:** $P(3 \mid \text{hot}) = 0.4$, $P(1 \mid \text{hot}) = 0.2$, $P(3 \mid \text{cold}) = 0.1$ → $0.4 \times 0.2 \times 0.1 = 0.008$.
- **State probability:** $P(\text{hot} \mid \text{start}) = 0.8$, $P(\text{hot} \mid \text{hot}) = 0.6$, $P(\text{cold} \mid \text{hot}) = 0.4$ → $0.8 \times 0.6 \times 0.4 = 0.192$.
- **Joint:** $0.008 \times 0.192 = 0.001536$.

**Exercise (slayt):**

- $P(1\,1\,1 \mid \text{cold cold hot}) = 0.5 \times 0.5 \times 0.2 = 0.05$
- $P(\text{cold cold hot}) = 0.2 \times 0.5 \times 0.5 = 0.05$
- $P(1\,1\,1, \text{cold cold hot}) = 0.05 \times 0.05 = 0.0025$

#### The Forward algorithm

- State'i bilmediğimiz için observation olasılığını **tüm olası state dizileri üzerinden toplamalıyız**:

$$
P(3\,1\,3) = P(3\,1\,3, \text{cold cold cold}) + P(3\,1\,3, \text{cold cold hot}) + \dots = \sum_{Q} P(O, Q)
$$

- **Hesaplama zorluğu:** $N$ state ve $T$ observation varsa $N^T$ dizi var → üstel maliyet.
- **Çözüm:** yine verimli bir dynamic programming algoritması — **Forward algorithm**, $O(N^2 T)$.
- $\alpha_t(j)$ = ilk $t$ observation'ı görüp $t$ anında $j$ state'inde olma olasılığı:

$$
\begin{aligned}
\alpha_1(j) &= \pi_j\, b_j(o_1) \\
\alpha_t(j) &= \sum_{i=1}^{N} \alpha_{t-1}(i)\, a_{ij}\, b_j(o_t) \\
P(O \mid \lambda) &= \sum_{i=1}^{N} \alpha_T(i)
\end{aligned}
$$

- Adımlar (notun anlatımıyla):
    - **Başlangıç:** her state için $\pi$ ile ilk observation'ın emission olasılığı çarpılır.
    - **İleri adımlar:** her sonraki observation için, önceki adımdaki tüm state'lerden gelen yolların ($A$) olasılıkları toplanır ve emission ($B$) ile çarpılır; olasılıklar ileriye aktarılır.
    - **Toplam:** son sütundaki tüm $\alpha$'lar toplanınca $P(O)$ bulunur.
- *3 1 3* için sonuç: $\alpha_1 = [0.32, 0.02]$ (H, C), $\alpha_2 = [0.0404, 0.069]$, $\alpha_3 = [0.023496, 0.005066]$ → $P(3\,1\,3) \approx 0.0286$.
- Aynı dizi için **Viterbi** en olası yolu **HOT COLD HOT** bulur: $0.8 \cdot 0.4 \times 0.4 \cdot 0.5 \times 0.5 \cdot 0.4 = 0.0128$.

### 3. Learning: the Forward-Backward (Baum-Welch) algorithm

- **Learning:** bir observation dizisi $O$ ve HMM'in state kümesi $Q$ verildiğinde $A$ ve $B$ parametrelerini öğren.
- Etiketsiz (unlabeled) gözlem dizileri ve gizli state kümesi elimizde; transition ve observation olasılıklarını nasıl öğreniriz?
- **Iterative algorithm:** $A$ ve $B$ için bir başlangıç tahmini yap (rastgele ya da belirli bir yaklaşımla) → iteratif olarak iyileştir. Diğer adı **Baum-Welch algorithm**; **EM (Expectation-Maximization)**'ın özel bir hâlidir.

#### Challenges

- State'ler görünür olsaydı olasılıkları **sayarak** hesaplamak kolay olurdu (yukarıdaki MLE).
- State'lerin sadece bir kısmı gizli olsaydı, çevredeki state'lerden tahmin edilebilirdi.
- Ama HMM'de **her state gizli!**

#### Nasıl çalışır?

1. Başlangıç olasılıklarını tahmin et.
2. Bir observation için **forward probability** hesapla.
3. Bu olasılık kütlesini (probability mass), bu forward olasılığına katkı veren **tüm farklı yollara dağıt**.
4. Bunun için **backward probability** gerekir: $t$ anında belirli bir state'te iken, $t+1$'den dizinin sonuna kadar olan observation'ları görme olasılığı.

#### Backward probability

$$
\begin{aligned}
\beta_T(i) &= 1 \\
\beta_t(i) &= \sum_{j=1}^{N} a_{ij}\, b_j(o_{t+1})\, \beta_{t+1}(j) \\
P(O \mid \lambda) &= \sum_{j=1}^{N} \pi_j\, b_j(o_1)\, \beta_1(j)
\end{aligned}
$$

![Backward olasılığı $\beta_t(i)$: $q_i$'den tüm $q_j$'lere $a_{ij}\, b_j(o_{t+1})\, \beta_{t+1}(j)$ toplamı — J&M Figure A.11](../../../NLP/fig/nlpB_backward_prob.png)

Şeklin açıklaması:

- $q_1, q_2, \dots, q_N$: gizli state'ler. Her biri belirli bir observation'ı üretme ve başka bir state'e geçme olasılığına sahip.
- $\beta_t(i)$: $t$ anında $q_i$'de olunduğunda, $t+1$'den itibaren dizinin geri kalanını görme olasılığı.
- $q_i$'den $q_j$'ye geçiş $a_{ij}$ ve $q_j$'nin $o_{t+1}$'i üretmesi $b_j(o_{t+1})$ çarpılır, $\beta_{t+1}(j)$ ile çarpılır ve **tüm $j$'ler üzerinden toplanır**. Hesap sondan başa doğru yapılır.

#### Transition probabilities ($\hat{a}_{ij}$)

- Geçiş olasılığı = $i$'den $j$'ye **beklenen** geçiş sayısı / $i$'den yapılan **beklenen** toplam geçiş sayısı:

$$
\hat{a}_{ij} = \frac{\text{expected number of transitions from state } i \text{ to state } j}{\text{expected number of transitions from state } i}
$$

- Bunun için: forward ile $t$ anında $i$'de olma, backward ile $t+1$ anında $j$'de olma olasılığı hesaplanır; tüm $t$'ler için yapılır ve olasılıklar üzerinde iterasyon yapılır.

![Forward-Backward: $\alpha_t(i)$ soldan, $\beta_{t+1}(j)$ sağdan; ortada $a_{ij}\, b_j(o_{t+1})$ — Rabiner (1989), J&M Figure A.12](../../../NLP/fig/nlpB_forward_backward.png)

$$
\xi_t(i, j) = \frac{\alpha_t(i)\, a_{ij}\, b_j(o_{t+1})\, \beta_{t+1}(j)}{P(O \mid \lambda)}
\qquad
\hat{a}_{ij} = \frac{\sum_{t=1}^{T-1} \xi_t(i, j)}{\sum_{t=1}^{T-1} \sum_{k=1}^{N} \xi_t(i, k)}
$$

- $\xi_t(i,j)$: $O$ verildiğinde $t$ anında $i$'de ve $t+1$ anında $j$'de olma olasılığı.

#### Observation probabilities ($\hat{b}_j$)

- Benzer hesap: $j$ state'inde $v_k$ sembolünü gözleme beklenen sayısı / $j$'de bulunma beklenen sayısı.

$$
\gamma_t(j) = \frac{\alpha_t(j)\, \beta_t(j)}{P(O \mid \lambda)}
\qquad
\hat{b}_j(v_k) = \frac{\sum_{t=1,\ o_t = v_k}^{T} \gamma_t(j)}{\sum_{t=1}^{T} \gamma_t(j)}
$$

- $\gamma_t(j)$: $t$ anında $j$ state'inde olma olasılığı.

#### İteratif güncelleme (EM)

- **E-step:** mevcut $A, B$ ile $\alpha$, $\beta$, sonra $\gamma$ ve $\xi$ hesaplanır (beklenen sayımlar).
- **M-step:** bu beklenen sayımlarla $\hat{a}_{ij}$ ve $\hat{b}_j(v_k)$ yeniden tahmin edilir.
- Yakınsayana kadar tekrarlanır; her iterasyonda likelihood azalmaz. Ama **local optimum**'a takılabilir, başlangıç önemlidir.

### Applications of HMMs

- Görünmeyen ama **etkileri gözlenebilen** bir veri dizisini geri kazanmak:
    - Speech recognition
    - Gene prediction
    - Computational finance
    - Time series analysis
    - Part-of-speech tagging

### HMM in code

#### NLTK — supervised HMM POS tagger (Brown corpus)

NLTK'nin `nltk/tag/hmm.py` modülündeki demo: Brown corpus'un *news* kategorisinden tag'li cümlelerle supervised eğitim (MLE + Lidstone smoothing), sonra test.

```python
def demo_pos():
    # demonstrates POS tagging using supervised training

    safe_print()
    safe_print("HMM POS tagging demo")
    safe_print()

    safe_print("Training HMM...")
    labelled_sequences, tag_set, symbols = load_pos(20000)
    trainer = HiddenMarkovModelTrainer(tag_set, symbols)
    hmm = trainer.train_supervised(
        labelled_sequences[10:],
        estimator=lambda fd, bins: LidstoneProbDist(fd, 0.1, bins),
    )

    safe_print("Testing...")
    hmm.test(labelled_sequences[:10], verbose=True)
```

> Kaynak: [nltk/tag/hmm.py — `demo_pos`](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/tag/hmm.py#L1248-L1264) — NLTK (develop, commit af02250)

- `estimator=LidstoneProbDist(fd, 0.1, bins)`: saf MLE yerine add-0.1 smoothing; görülmemiş kelime-tag çiftleri sıfır olasılık almasın diye (Week 4'teki smoothing ile aynı fikir).
- Eğitilmiş modelle `hmm.tag(["janet", "will", "back", "the", "bill"])` Viterbi ile en olası tag'leri döndürür; `hmm.probability(seq)` forward ile likelihood verir.

#### NLTK — Viterbi'nin içi (`_best_path`)

NLTK'nin Viterbi uygulaması log-space'te çalışır (`P` = log $\pi$, `X` = log $A$, `O` = log $B$); `V` trellis, `B` backpointer tablosudur:

```python
    def _best_path(self, unlabeled_sequence):
        T = len(unlabeled_sequence)
        N = len(self._states)
        self._create_cache()
        self._update_cache(unlabeled_sequence)
        P, O, X, S = self._cache

        V = np.zeros((T, N), np.float32)
        B = -np.ones((T, N), int)

        V[0] = P + O[:, S[unlabeled_sequence[0]]]
        states = np.arange(N)
        for t in range(1, T):
            # vs[i, j] is the score of reaching state j at t from state i
            vs = V[t - 1, :, np.newaxis] + X
            best = np.argmax(vs, axis=0)
            V[t] = vs[best, states] + O[:, S[unlabeled_sequence[t]]]
            B[t] = best

        current = np.argmax(V[T - 1, :])
        sequence = [current]
        for t in range(T - 1, 0, -1):
            last = B[t, current]
            sequence.append(last)
            current = last

        sequence.reverse()
        return list(map(self._states.__getitem__, sequence))
```

> Kaynak: [nltk/tag/hmm.py — `_best_path`](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/tag/hmm.py#L388-L415) — NLTK (develop, commit af02250)

- Formüldeki $v_{t-1}(i)\, a_{ij}$ çarpımı burada log toplamı `V[t-1, :, np.newaxis] + X`; `argmax` backpointer'ı verir.

#### NLTK — Baum-Welch (unsupervised) eğitimi

```python
    trainer = HiddenMarkovModelTrainer(tag_set, list(symbols))
    hmm = trainer.train_supervised(
        sentences[test : test + supervised],
        estimator=lambda fd, bins: LidstoneProbDist(fd, 0.1, bins),
    )

    hmm.test(sentences[:test], verbose=verbose)

    safe_print("Training (unsupervised, %d sentences)..." % unsupervised)
    # it's rather slow - so only use 10 samples by default
    unlabeled = _untag(sentences[test + supervised :])
    hmm = trainer.train_unsupervised(
        unlabeled, model=hmm, max_iterations=max_iterations
    )
    hmm.test(sentences[:test], verbose=verbose)
```

> Kaynak: [nltk/tag/hmm.py — `demo_pos_bw`](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/tag/hmm.py#L1292-L1306) — NLTK (develop, commit af02250)

- Önce az sayıda etiketli cümleyle başlangıç $A, B$ tahmini (supervised), sonra etiketsiz cümlelerle `train_unsupervised` = Forward-Backward iterasyonları. Slayttaki "estimate initial A and B → iteratively improve" adımının birebir karşılığı.

#### Sıfırdan: ice-cream HMM'inde Forward ve Viterbi (NumPy)

```python
import numpy as np

states = ["HOT", "COLD"]
pi = np.array([0.8, 0.2])                  # P(HOT|start), P(COLD|start)
A = np.array([[0.6, 0.4],                  # HOT  -> HOT, COLD
              [0.5, 0.5]])                 # COLD -> HOT, COLD
B = np.array([[0.2, 0.4, 0.4],             # P(1|HOT), P(2|HOT), P(3|HOT)
              [0.5, 0.4, 0.1]])            # P(1|COLD), P(2|COLD), P(3|COLD)
obs = [3, 1, 3]
o = [x - 1 for x in obs]                   # 1,2,3 -> sütun indeksi 0,1,2

def forward(pi, A, B, o):
    alpha = pi * B[:, o[0]]
    for t in range(1, len(o)):
        alpha = (alpha @ A) * B[:, o[t]]   # sum_i alpha(i) a_ij * b_j(o_t)
    return alpha.sum()

def viterbi(pi, A, B, o):
    v = pi * B[:, o[0]]
    backptr = []
    for t in range(1, len(o)):
        scores = v[:, None] * A            # scores[i, j] = v(i) * a_ij
        backptr.append(scores.argmax(axis=0))
        v = scores.max(axis=0) * B[:, o[t]]
    best = [int(v.argmax())]
    for bp in reversed(backptr):
        best.append(int(bp[best[-1]]))
    return [states[i] for i in reversed(best)], v.max()

print(forward(pi, A, B, o))   # 0.028562
print(viterbi(pi, A, B, o))   # (['HOT', 'COLD', 'HOT'], 0.0128)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (parametreler J&M Figure A.2'den).

### Summary (Week 8 — HMM)

- HMM bir **sequence labeling algorithm**'dır: bir observation kümesi verildiğinde dizideki her observation'a önceden tanımlı state'lerden birini atar.
- **Three uses of HMMs:**
    - Observation likelihood'unu hesaplamak (Forward).
    - Verilen observation'lar için en iyi state dizisini bulmak (Viterbi).
    - Observation ve state'ler verildiğinde transition ve emission olasılıklarını öğrenmek (Forward-Backward).
- Hedef verinin doğrudan gözlenemediği ama ilişkili verinin görülebildiği uygulamalarda faydalıdır.

### Sık yapılan hatalar / sınav tuzakları

- **$P(w \mid t)$ vs $P(t \mid w)$:** emission $B$ = "tag verildiğinde kelime" ($4046/13124$ = MD'lerin içinde *will* oranı), tersi değil.
- MLE transition'da payda **önceki tag**'in sayısıdır: $C(t_{i-1})$, $C(t_i)$ değil.
- **Joint ≠ conditional:** $P(O, Q) = P(O \mid Q) P(Q)$. Slaytlardaki "$P(1,3 \mid HH)$" yazımı aslında joint.
- Joint hesaplarken **başlangıç olasılığını ($\pi$) unutma** — ice-cream'de $P(\text{hot} \mid \text{start}) = 0.8$.
- **Forward = sum, Viterbi = max.** Forward bir olasılık (likelihood) verir; Viterbi bir dizi + o dizinin olasılığını.
- Brute force $N^T$; Forward/Viterbi $O(N^2 T)$. Baum-Welch iterasyon başına $O(N^2 T)$ ama global optimumu garanti etmez.
- Küçük olasılık çarpımları underflow yapar → **log-space** (çarpım → toplam).
- Viterbi'de en olası **tek** etiket dizisi bulunur; her pozisyonda ayrı ayrı en olası tag'i seçmek (posterior decoding, $\gamma$ ile) farklı sonuç verebilir.

### Endüstride

- Klasik HMM POS tagger'ları bugün çoğunlukla **baseline/öğretim** amaçlı; üretimde CRF, BiLSTM-CRF ve Transformer token classifier'lar (spaCy, Stanza, HF) kullanılıyor. Yine de Viterbi decoding **CRF katmanlarında** (ör. BiLSTM-CRF, `torchcrf`) ve **beam search** fikrinin atası olarak yaşıyor.
- HMM'ler hâlâ: speech recognition'ın klasik GMM-HMM/hybrid sistemlerinde (Kaldi), biyoinformatikte (gene finding, profile HMM — HMMER), finansta (regime switching modelleri) ve time series'te kullanılıyor.
- Python araçları: `nltk.tag.hmm`, `hmmlearn` (sürekli/ayrık emission'lı HMM, Baum-Welch), `pomegranate`.

### Pratik

- **Soru (Tophat):** Başlangıç dağılımı HOT/COLD/WARM = [0.1, 0.7, 0.2]; HOT HOT HOT HOT ve COLD HOT COLD HOT olasılığı?
    - **Cevap:** $0.1 \times 0.6^3 = 0.0216$; $0.7 \times 0.1 \times 0.1 \times 0.1 = 0.0007$.
- **Soru:** $P(1\,1\,1 \mid \text{cold cold hot})$, $P(\text{cold cold hot})$ ve $P(1\,1\,1, \text{cold cold hot})$?
    - **Cevap:** $0.05$, $0.05$, $0.0025$.
- **Soru:** *This is a simple sentence* için $\langle s \rangle$ DT VB DT JJ NN transition olasılığı?
    - **Cevap:** $0.2026 \times 0.0002 \times 0.2231 \times 0.2157 \times 0.4509 \approx 8.8 \times 10^{-7}$; $\log_{10} \approx -6.06$.
- **Soru:** Ice-cream gözlemi (1, 3) için en olası hava durumu?
    - **Cevap:** HH, $0.0384$ (CH 0.02, HC 0.0064, CC 0.005).
- **Soru:** *3 1 3* için $P(O)$ (Forward) ve en olası dizi (Viterbi)?
    - **Cevap:** $P(3\,1\,3) \approx 0.0286$; Viterbi: HOT COLD HOT, $0.0128$.
- **Soru (Tophat, Week 9):** Sabancı kampüsüne son üç yıldır kar yağmadıysa bu yıl için tahminin? (Markov chain esprisi: sadece "dünkü" state'e bakarsan, NO-SNOW → NO-SNOW geçişi yüksek; cevap "kar yok".)

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Appendix A "Hidden Markov Models" ve Chapter 18 "Sequence Labeling for Parts of Speech and Named Entities". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/) — [A.pdf](https://web.stanford.edu/~jurafsky/slp3/A.pdf)
- Rabiner, L. R. (1989). A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition. *Proceedings of the IEEE*, 77(2), 257–286. [doi:10.1109/5.18626](https://doi.org/10.1109/5.18626)
- Eisner, J. (2002). An Interactive Spreadsheet for Teaching the Forward-Backward Algorithm. ACL Workshop on Effective Tools and Methodologies for Teaching NLP and CL. [ACL Anthology W02-0102](https://aclanthology.org/W02-0102/)
- Baum, L. E. (1972). An inequality and associated maximization technique in statistical estimation for probabilistic functions of Markov processes. *Inequalities* III, 1–8.
- Viterbi, A. J. (1967). Error bounds for convolutional codes and an asymptotically optimum decoding algorithm. *IEEE Transactions on Information Theory*, 13(2), 260–269. [doi:10.1109/TIT.1967.1054010](https://doi.org/10.1109/TIT.1967.1054010)
- NLTK source: [nltk/tag/hmm.py](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/tag/hmm.py)
