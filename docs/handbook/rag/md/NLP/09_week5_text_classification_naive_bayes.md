---
course: NLP
course_title: "Natural Language Processing"
title: "Week 5 — Text Classification and Naive Bayes"
language: tr
source: NLP/09_week5_text_classification_naive_bayes.md
covers:
  - "Text classification görevleri (spam, sentiment, authorship, topic, language ID) ve formal tanım."
  - "Rule-based vs. supervised machine learning sınıflandırma; LLM'lerin classifier olarak kullanımı."
  - "Bag-of-Words ve Naive Bayes: Bayes rule, MAP, iki varsayım, prior/likelihood tahmini, Laplace smoothing, log space."
  - "Worked example (add-1), Binary Multinomial NB, negation handling (NOT_), unknown words."
  - "Classifier evaluation: confusion matrix, accuracy, precision/recall/F1, micro vs. macro averaging; classification'ın zararları."
sections:
  - {line: 55, title: "Learning goals (Week 5)"}
  - {line: 62, title: "Text Classification — örnekler"}
  - {line: 73, title: "Applications of Text Classification"}
  - {line: 83, title: "Formal definition"}
  - {line: 90, title: "Rule-based Classification"}
  - {line: 106, title: "Supervised Machine Learning"}
  - {line: 137, title: "Bag-of-Words"}
  - {line: 157, title: "Naïve Bayes Formulation"}
  - {line: 170, title: "Naïve Bayes Classifier"}
  - {line: 242, title: "Estimating $P(c)$"}
  - {line: 257, title: "Multiplying lots of probabilities, again"}
  - {line: 269, title: "NB Model: Learning Phase"}
  - {line: 314, title: "Alternative feature sets"}
  - {line: 322, title: "Unknown words"}
  - {line: 330, title: "Advantages of Naïve Bayes"}
  - {line: 337, title: "Problems with NB"}
  - {line: 345, title: "Worked Example — Sentiment Analysis with add-1 smoothing"}
  - {line: 390, title: "Binary Multinomial NB"}
  - {line: 432, title: "Dealing with negation"}
  - {line: 457, title: "scikit-learn ile Naive Bayes metin sınıflandırma"}
  - {line: 487, title: "Evaluating Classifiers"}
  - {line: 602, title: "Harms of Classification"}
  - {line: 643, title: "Learning goals (Week 5) — revisited"}
  - {line: 649, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 660, title: "Endüstride"}
  - {line: 667, title: "Pratik"}
  - {line: 678, title: "Kaynaklar"}
---

## Week 5 — Text Classification and Naive Bayes

**Bu bölümde:**

- Text classification görevleri (spam, sentiment, authorship, topic, language ID) ve formal tanım.
- Rule-based vs. supervised machine learning sınıflandırma; LLM'lerin classifier olarak kullanımı.
- Bag-of-Words ve Naive Bayes: Bayes rule, MAP, iki varsayım, prior/likelihood tahmini, Laplace smoothing, log space.
- Worked example (add-1), Binary Multinomial NB, negation handling (NOT_), unknown words.
- Classifier evaluation: confusion matrix, accuracy, precision/recall/F1, micro vs. macro averaging; classification'ın zararları.

> Ana kaynak: SLP3 Chapter 4 "Naive Bayes, Text Classification, and Sentiment". Week 5 slaytları "Text Classification".

### Learning goals (Week 5)

1. Describe classification tasks.
2. Understand how classification works.
3. Apply Naïve Bayes classifiers to a classification task.
4. Apply logistic regression to a classification task (sonraki bölüm).

### Text Classification — örnekler

- **Is this spam?** E-postayı spam / not spam olarak ayır.
- **What is the sentiment?**
    - *unbelievably disappointing* → negative
    - *Full of zany characters and richly applied satire, and some great plot twists* → positive
    - *this is the greatest screwball comedy ever filmed* → positive
    - *It was pathetic. The worst part about it was the boxing scenes.* → negative
- **Who is the author?** The Federalist Papers (1787–88): Alexander Hamilton, James Madison ve John Jay'in New York'u ABD Anayasası'nı onaylamaya ikna etmek için anonim yazdığı denemeler. 12 tanesinin yazarı (Hamilton mı Madison mı) belirsizdi; **1963'te Mosteller ve Wallace Bayesian yöntemlerle çözdü** (Madison).
- **What is the topic?** Bir MEDLINE makalesini MeSH Subject Category Hierarchy'deki konulardan birine ata (Antagonists and Inhibitors, Blood Supply, Chemistry, Drug Therapy, Embryology, Epidemiology, …).

### Applications of Text Classification

Metnin içeriğini kategorilere ayırma:

- **Spam detection:** spam / not spam; genellikle spam ve normal mesajların etiketlendiği veriyle eğitilen modeller.
- **Sentiment analysis:** positive / negative / neutral; sosyal medya analizi, ürün yorumları, kamuoyunu anlamak.
- **Topic classification:** sports, finance, health, technology… Haber kategorizasyonu, içerik filtreleme.
- **Language identification:** Turkish, Japanese, Spanish… Çok dilli sistemlerin ilk adımı.
- **Protein sequence classification:** metin dışı ama aynı teknikler biyolojik dizileri protein ailelerine/fonksiyonlarına ayırmak için kullanılıyor (biyolojik araştırma, ilaç keşfi).

### Formal definition

- **Input:**
    - a document $d$ (cümle, paragraf, makale, e-posta…),
    - a fixed set of classes $C = \{c_1, c_2, \ldots, c_J\}$ (ör. spam/not spam; positive/negative/neutral; health/finance/sports).
- **Output:** a predicted class $c \in C$ — dokümanın en olası ait olduğu kategori.

### Rule-based Classification

Uzmanların dikkatle hazırladığı **if-then kuralları** ile sınıflandırma.

- **Örnekler:**
    - E-posta adresi bir **deny-list**'teyse VEYA metinde "tax return" geçiyorsa → spam.
    - Belirli bir semptom kombinasyonu varsa → hasta risk altında.
- **High accuracy is possible:** kurallar kesin ve domain'e özel olduğu için doğruluk yüksek olabilir.
- **Rule creation is not trivial:** expert knowledge gerekir; tüm durumları kapsayan kural yazmak zor (ör. tıbbi teşhis kuralları derin tıp bilgisi ister).
- **Very domain-specific:** her şey bu şekilde sınıflandırılamaz; spam kuralları sentiment ya da topic için işe yaramaz, her domain için yeniden tasarlanmalı.
- **Robustness:** tasarlandığı durumlarda sağlam, ama görülmemiş durumlara ve veri değişimine uyum sağlayamaz.
- **High precision but low recall:**
    - Bir kural tetiklendiğinde neredeyse kesin doğrudur ("tax refund" geçiyorsa büyük ihtimalle spam) → **precision yüksek**.
    - Ama kurallar çok spesifik olduğu için birçok gerçek pozitifi kaçırır → çok **TP, FN olarak kaçar** → **recall düşük**. Örn. bariz anahtar kelime içermeyen spam'ler.
    - Tıbbi örnek: sadece belirli kanser semptomlarına bakan sistem, daha az yaygın semptomları olan hastaları kaçırır (false negative).

### Supervised Machine Learning

Classification, etiketli veriden **öğrenilebilir**.

- **Input:**
    - a document $d$,
    - a fixed set of classes $C = \{c_1, c_2, \ldots, c_J\}$,
    - a training set of $m$ hand-labeled documents $(d_1, c_1), \ldots, (d_m, c_m)$.
- **Output:** a learned classifier $\gamma : d \to c$.

**Key models:**

- Naïve Bayes
- Logistic regression
- Support Vector Machines (SVM)
- k-nearest neighbours (kNN)
- Neural networks

**Pre-trained large language models can be used as classifiers!**

- **Fine-tuned** as classifiers (ör. BERT + classification head).
- **Prompted** to give a classification (zero/few-shot).

```python
>>> pipe = pipeline("text-classification")
>>> pipe("This restaurant is awesome")
[{'label': 'POSITIVE', 'score': 0.9998743534088135}]
```

> Kaynak: [Pipelines — Hugging Face Transformers](https://huggingface.co/docs/transformers/main/en/main_classes/pipelines) — `transformers` dokümantasyonu, `pipeline()` örneği (`from transformers import pipeline` importu sayfada önceki satırlarda)

### Bag-of-Words

- N-gram'ları cümle/doküman temsili olarak tanımlamıştık; classification için de kullanılabilir, **ama birçok classification görevinde sıralı düzen (sequential order) o kadar bilgilendirici değil**.
- Çoğu zaman kelimelerin kendisi yeterli; **hangi kelimelerin geçtiği, hangi sırayla geçtiğinden daha önemli**.
- **Bag-of-Words (BoW):** dokümanı kelimelerin sırasını yok sayan bir "torba" olarak temsil et. "I love cats" ile "Cats love I" aynı temsil edilir.
- Doküman, kelime sayılarından (ya da var/yok binary göstergelerinden) oluşan bir vektör olur.
- **Naïve Bayes:** Bayes rule'a dayanan, BoW temsiliyle çalışan basit ("naive") bir olasılıksal sınıflandırıcı. Kelimeler arası bağımsızlık varsayar → hızlı ve büyük veri için verimli.

![Bag-of-words sezgisi: film yorumu kelimelerine ayrılıp torbaya atılıyor, sıra kayboluyor, geriye sadece kelime sayıları kalıyor](../../../NLP/fig/nlpA_book_slp3_figB_1.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure B.1 — [Appendix B "Naive Bayes Classification" PDF](https://web.stanford.edu/~jurafsky/slp3/B.pdf)

Soldaki yorum, aşağıdaki formüldeki dokümanın ta kendisi; sağdaki liste onun BoW temsili (*it* 6, *I* 5, *the* 4, ...). Sınıflandırıcı sadece bu sayıları görüyor.

$$
\gamma\left(\text{"I love this movie! It's sweet, but with satirical humor..."}\right) = c
\quad\text{where the doc is represented as}\quad
\{\text{it}: 6,\ \text{I}: 5,\ \text{the}: 4,\ \ldots,\ \text{seen}: 2,\ \text{sweet}: 1,\ \text{whimsical}: 1,\ \text{recommend}: 1,\ \text{happy}: 1,\ \ldots\}
$$

### Naïve Bayes Formulation

Bir doküman $d$ ve bir sınıf $c$ için Bayes rule:

$$
P(c \mid d) = \frac{P(d \mid c)\, P(c)}{P(d)}
$$

- $P(c \mid d)$: **posterior** — $d$ verildiğinde $c$ sınıfına ait olma olasılığı.
- $P(d \mid c)$: **likelihood** — $c$ verildiğinde $d$'nin doküman olarak ortaya çıkma olasılığı.
- $P(c)$: **prior** — $c$'nin olasılığı.
- $P(d)$: $d$'nin olasılığı (evidence).

### Naïve Bayes Classifier

Sınıflandırıcı, doküman $d$ verildiğinde posterior $P(c \mid d)$'yi maksimize eden sınıfı bulmaya çalışır:

$$
c_{\text{MAP}} = \underset{c \in C}{\operatorname{argmax}}\ P(c \mid d)
= \underset{c \in C}{\operatorname{argmax}}\ \frac{P(d \mid c)\, P(c)}{P(d)}
= \underset{c \in C}{\operatorname{argmax}}\ P(d \mid c)\, P(c)
$$

- Bu işleme **MAP** ("maximum a posteriori") tahmini denir: posterior'a göre en olası sınıfı seçer.
- Sınıflar karşılaştırılırken paydadaki $P(d)$ sabittir (tüm sınıflar için aynı) → **dropping the denominator**.
- Kalan iki terim: $P(d \mid c)$ = **"likelihood"**, $P(c)$ = **"prior"**.

#### $P(d \mid c)$'yi modelleme

Bir sınıf verildiğinde dokümanı modellemek için kullanabileceğimiz **features**:

- **Tüm kelimeler (all words):** belgedeki her kelimenin varlığı ya da sayısı.
- **En bilgilendirici kelimeler (most informative words):** sadece sınıfları ayırt etmede en etkili kelimeler.
- **Kelime türleri (part-of-speech tags):** isim, fiil, sıfat vb. — dilbilgisel yapının rolü.

Feature'lar seçildikten sonra doküman bu feature'larla temsil edilir:

$$
P(d \mid c) = P(f_1, f_2, \ldots, f_n \mid c)
$$

- $f_1, \ldots, f_n$: belgedeki her bir feature (ör. kelimeler).
- Bu ortak olasılığı doğrudan tahmin etmek imkânsız (çok fazla kombinasyon) → iki varsayım.

#### Naïve Bayes assumptions

1. **Bag-of-Words assumption:** Feature'ların **pozisyonu önemli değil**. Belgedeki kelimelerin hangi sırada yer aldığının olasılık hesabında etkisi yok; sıralı ilişki göz ardı edilir.
2. **Conditional independence assumption:** Sınıf verildiğinde feature olasılıkları $P(f_i \mid c_j)$ **birbirinden bağımsız**:

$$
P(f_1, f_2, \ldots, f_n \mid c) \approx P(f_1 \mid c)\, P(f_2 \mid c) \cdots P(f_n \mid c)
$$

Kelimeler feature'ımızsa: bir kelimenin geçme olasılığı

- **sınıfa** bağlı,
- **önceki/sonraki kelimelere bağlı değil**,
- **dokümandaki diğer kelimelere bağlı değil**.

Yani her feature'ın her dokümandaki **sayısı** ile ilgileniyoruz:

| Doc | the | fantastic | awesome | catastrophic | troubling | nightmare | sentiment |
|---|---|---|---|---|---|---|---|
| doc1 | 14 | 3 | 2 | 0 | 1 | 0 | + |
| doc2 | 26 | 0 | 0 | 5 | 2 | 1 | − |
| doc3 | 8 | 1 | 2 | 0 | 0 | 2 | + |
| doc4 | 21 | 0 | 0 | 0 | 1 | 0 | − |
| doc5 | 18 | 0 | 1 | 0 | 0 | 0 | + |

#### Final NB equation

$$
c_{\text{NB}} = \underset{c_j \in C}{\operatorname{argmax}}\ P(c_j) \prod_{x \in X} P(x \mid c_j)
$$

Kelimelerle (dokümandaki tüm pozisyonlar üzerinde):

$$
c_{\text{NB}} = \underset{c_j \in C}{\operatorname{argmax}}\ P(c_j) \prod_{i \in \text{positions}} P(w_i \mid c_j)
$$

- $P(c_j)$: sınıf $c_j$'nin **prior** olasılığı — hiçbir veri gözlenmeden önce o sınıfın ortaya çıkma olasılığı (sınıfın tüm belgeler içindeki oranı).
- $P(x \mid c_j)$: sınıf $c_j$ verildiğinde feature $x$'in görülme olasılığı.
- Her feature için olasılık hesaplanır ve çarpılır, prior ile de çarpılır; bu her sınıf için yapılır, en yüksek değeri veren sınıf seçilir.

### Estimating $P(c)$

Yine MLE ile:

- $c$ sınıfına ait doküman sayısını say,
- corpus'taki toplam doküman sayısına böl.

$$
\hat{P}(c_j) = \frac{N_{c_j}}{N_{\text{total}}}
$$

- $N_{c_j}$: $c_j$ sınıfındaki doküman sayısı; $N_{\text{total}}$: toplam doküman sayısı.
- Bir sınıf veri setinde daha sık geçiyorsa, $d$'ye hiç bakmadan bile daha yüksek olasılığa sahiptir.
- Yukarıdaki tabloda: 3 pozitif, 2 negatif doküman → $P(+) = 3/5 = 0.6$, $P(-) = 2/5 = 0.4$.

### Multiplying lots of probabilities, again

- Language model'deki gibi yine çok sayıda küçük olasılığı çarpıyoruz → **floating-point underflow**.
- Log kullan: $\log(ab) = \log a + \log b$.

$$
c_{\text{NB}} = \underset{c_j \in C}{\operatorname{argmax}} \left[ \log P(c_j) + \sum_{i \in \text{positions}} \log P(w_i \mid c_j) \right]
$$

- **Sınıfların sıralaması değişmez** (log monoton artan).
- Bu bir **linear model**: log uzayında ağırlıkların toplamının maksimumu → **Naive Bayes is a linear classifier.**

### NB Model: Learning Phase

Feature/kelime olasılıklarını training data'dan öğren. Basit: MLE — frekansları kullan.

$$
\hat{P}(w_i \mid c_j) = \frac{\text{count}(w_i, c_j)}{\sum_{w \in V} \text{count}(w, c_j)}
$$

- Pay: $w_i$'nin $c_j$ sınıfındaki tüm dokümanlarda toplam geçiş sayısı. Payda: $c_j$ sınıfındaki **tüm kelimelerin** toplam sayısı.
- Pratikte: her sınıfın tüm dokümanlarını tek bir büyük "mega-doküman"da birleştirip kelime frekanslarını say.

#### Laplace smoothing for NB

- $\text{count}(\text{catastrophic}, +) = 0$ ise ne olur? → $P(\text{catastrophic} \mid +) = 0$ ve çarpım 0. "*Catastrophically awesome*" hiçbir zaman positive olamaz!
- Smoothing kullan, ör. add-1 (Laplace):

$$
\hat{P}(w_i \mid c) = \frac{\text{count}(w_i, c) + 1}{\left(\sum_{w \in V} \text{count}(w, c)\right) + |V|}
$$

- $|V|$: tüm sınıflardaki kelimelerin birleşik vocabulary büyüklüğü.

![TRAIN NAIVE BAYES ve TEST NAIVE BAYES fonksiyonları: log prior, add-1 smoothing'li log likelihood ve test'te log olasılıkların toplanıp argmax alınması](../../../NLP/fig/nlpA_book_slp3_figB_2.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure B.2 — [Appendix B "Naive Bayes Classification" PDF](https://web.stanford.edu/~jurafsky/slp3/B.pdf)

Algoritma bu bölümün tamamını tek kutuda topluyor: `logprior[c]` = $\log P(c)$, `bigdoc[c]` = yukarıdaki "mega-doküman", `loglikelihood[w,c]` = add-1 smoothing'li $\log P(w \mid c)$. Test'te çarpım yerine log'lar toplanıyor (underflow'a karşı) ve vocabulary'de olmayan kelimeler atlanıyor (unknown words).

#### Learn the probabilities — örnek

Yukarıdaki 5 dokümanlık tabloyla ($|V| = 6$):

- Pozitif sınıftaki toplam kelime: doc1 (20) + doc3 (13) + doc5 (19) = **52**.
- Negatif sınıftaki toplam kelime: doc2 (34) + doc4 (22) = **56**.

$$
P(\text{fantastic} \mid +) = \frac{(3 + 1 + 0) + 1}{52 + |V|} = \frac{5}{52 + 6} = \frac{5}{58}
$$

$$
P(\text{fantastic} \mid -) = \frac{(0 + 0) + 1}{56 + |V|} = \frac{1}{56 + 6} = \frac{1}{62}
$$

(Slaytta pay "3+1+0+1" diye yazılmış: üç pozitif dokümandaki sayılar 3, 1, 0 ve add-1 için +1.)

### Alternative feature sets

- **Varlık > frekans:** Kelime frekansı yerine sadece **var olup olmadığına** bakılabilir — beş kez "fantastic" geçmesi, bir kez geçmesinden pek daha bilgilendirici değil (→ Binary NB).
- **Kelimelerin bir alt kümesi:**
    - Stopword'leri çıkar ("ve", "ama" gibi sık ama anlamca az katkılı kelimeler).
    - Sadece en bilgilendirici kelimeleri kullan, ör. **sentiment lexicon**'daki duygu kelimeleri.
- **Başka feature'lar:** bigram'lar, part-of-speech tag'leri vb.

### Unknown words

- Test setinde training'de hiç görülmemiş kelimeler çıkabilir.
- **Yok say:** onlar için hiçbir olasılık dahil etme.
    - Kararı değiştirmezler: her sınıf için olasılık hesaplıyoruz ve (bir değer eklenecek olsa) tüm sınıflara aynı ekleme yapılacaktı.
- **N-gram smoothing ile karıştırma:** NB'deki smoothing, **bazı sınıflarda görülüp diğerlerinde görülmeyen** kelimeler içindir.
- Bir kelime training data'da **hiçbir sınıfta** görülmediyse → ignore.

### Advantages of Naïve Bayes

- **Very easy to implement and run.**
- **Very fast** to train and classify new documents.
- **Usually works well** — birçok görevde tatmin edici sonuç.
- **Should be your baseline method for any classification task!** Karşılaştırma yapabileceğin temel performansı verir. Görece az veriyle de çalışır.

### Problems with NB

- **It is naïve (duh).** Tüm feature'ların bağımsız olduğunu varsayar; gerçekte genelde öyle değil.
- **Örnek:** Kategoriler travel, health, sports; feature'lar beach, sun, ski, pill, illness, food, protein. Feature'lar bağımsız mı?
    - Travel verildiğinde "beach" görmek "sun"ı **daha olası**, "ski"yi **daha az olası** yapar. Yani bazı feature'lar birbirini etkiler.
- **Sonuç:** Bağımsızlık varsayımı, birbiriyle ilişkili kanıtları ayrı ayrı sayıp çarptığı için NB'yi sonuçlarında **overconfident** yapar.
- **Echo chamber benzetmesi:** Aynı çevreden insanlardan görüş alıp inancında giderek daha kesinleşmek gibi — farklı görüşleri dikkate almadan aynı kaynaktan gelen "kanıtlar" yargıyı pekiştirir.

### Worked Example — Sentiment Analysis with add-1 smoothing

Training ve test verisi (SLP3 4.3):

| Cat | Documents | |
|---|---|---|
| Training − | just plain boring | |
| Training − | entirely predictable and lacks energy | |
| Training − | no surprises and very few laughs | |
| Training + | very powerful | |
| Training + | the most fun film of the summer | |
| Test ? | predictable with no fun | |

1. **Prior from training:**

$$
P(-) = \frac{3}{5}, \qquad P(+) = \frac{2}{5}
$$

2. **Drop "with":** "with" training data'da hiç geçmiyor → unknown word, yok say.

3. **Likelihoods from training** — $|V| = 20$ (training'deki farklı kelime sayısı), negatif sınıfta 14 token, pozitif sınıfta 9 token:

$$
p(w_i \mid c) = \frac{\text{count}(w_i, c) + 1}{\left(\sum_{w \in V} \text{count}(w, c)\right) + |V|}
$$

| | $P(\cdot \mid -)$ | $P(\cdot \mid +)$ |
|---|---|---|
| predictable | $\frac{1+1}{14+20}$ | $\frac{0+1}{9+20}$ |
| no | $\frac{1+1}{14+20}$ | $\frac{0+1}{9+20}$ |
| fun | $\frac{0+1}{14+20}$ | $\frac{1+1}{9+20}$ |

4. **Scoring the test set** $S$ = "predictable no fun":

$$
P(-)\,P(S \mid -) = \frac{3}{5} \times \frac{2 \times 2 \times 1}{34^3} = 6.1 \times 10^{-5}
$$

$$
P(+)\,P(S \mid +) = \frac{2}{5} \times \frac{1 \times 1 \times 2}{29^3} = 3.2 \times 10^{-5}
$$

→ Model **negative** tahmin eder.

### Binary Multinomial NB

- **Occurrence is more important than the frequency:** Kelimenin bir belgede kaç kez geçtiğinden çok, geçip geçmediği önemli.
- **In each document, clip the word counts at 1:** Bir kelime belgede birden fazla geçse bile tek bir kez geçmiş gibi kabul edilir ("great" bir belgede 3 kez geçse binarization sonrası 1).
- Sonra NB aynı denklemle, bu kırpılmış sayımlarla hesaplanır:

$$
c_{\text{NB}} = \underset{c_j \in C}{\operatorname{argmax}}\ P(c_j) \prod_{i \in \text{positions}} P(w_i \mid c_j)
$$

![Binary Multinomial NB: dört doküman, per-document binarization ve NB vs. binary sayımlar](../../../NLP/fig/nlpA_binary_nb.png)

Four original documents:

- − *it was pathetic the worst part was the boxing scenes*
- − *no plot twists or great scenes*
- \+ *and satire and great plot twists*
- \+ *great scenes great film*

After per-document binarization:

- − *it was pathetic the worst part boxing scenes*
- − *no plot twists or great scenes*
- \+ *and satire great plot twists*
- \+ *great scenes film*

| | NB counts + | NB counts − | Binary counts + | Binary counts − |
|---|---|---|---|---|
| and | 2 | 0 | 1 | 0 |
| great | 3 | 1 | 2 | 1 |
| the | 0 | 2 | 0 | 1 |
| was | 0 | 2 | 0 | 1 |
| scenes | 1 | 2 | 1 | 2 |

- **Counts can still be 2! Binarization is within-doc!** "scenes" iki farklı negatif dokümanda geçtiği için binary sayımı hâlâ 2.

![Pang et al. (2002): film yorumlarında NB, MaxEnt (ME) ve SVM'in 3-fold cross-validation accuracy'leri; feature set'leri ve frequency vs. presence karşılaştırması](../../../NLP/fig/nlpA_paper_pang2002_fig3.png)

> Figür: Pang, Lee & Vaithyanathan (2002), *Thumbs up? Sentiment Classification using Machine Learning Techniques*, Figure 3 — [ACL Anthology W02-1011](https://aclanthology.org/W02-1011/)

"Occurrence is more important than the frequency" fikrinin kaynağı bu deney: (1) ve (2) satırları aynı unigram feature'ları kullanıyor, tek fark frekans yerine **presence** (binary). NB 78.7 → 81.0'a çıkıyor. Bigram eklemek (3) ya da sadece sıfatları kullanmak (6) belirgin bir kazanç sağlamıyor.

### Dealing with negation

- Week 3'teki lexicon tabanlı sentiment örneği (Jupyter notebook) negation'ı hesaba katmıyordu.
- Negation, pozitif kelimelerin anlamını negatife çevirir:
    - *I really don't like this*
    - *This is not delicious*
- **Bir yaklaşım (Das & Chen 2001; Pang et al. 2002):** negation kelimesi ile sonraki noktalama işareti arasındaki her kelimenin başına **`NOT_`** ekle.

```text
didn't like this movie , but I
→ didn't NOT_like NOT_this NOT_movie , but I
```

- Böylece "NOT_like" gibi yeni feature'lar oluşur; model olumsuzluk bilgisini kelimenin tek başına taşıdığı olumlu/olumsuz anlamın ötesinde öğrenir. Türkçe örnek: "Bu filmi sevmedim, ama ben…" — Türkçede negation çoğu zaman fiile ek olarak gelir (-me/-ma), bu yüzden morfolojik analiz gerekir.

NLTK'de aynı fikir `mark_negation` ile (önek yerine `_NEG` soneki ekler):

```python
>>> sent = "I didn't like this movie . It was bad .".split()
>>> mark_negation(sent)
['I', "didn't", 'like_NEG', 'this_NEG', 'movie_NEG', '.', 'It', 'was', 'bad', '.']
```

> Kaynak: [nltk.sentiment.util module](https://www.nltk.org/api/nltk.sentiment.util.html) — NLTK, `nltk.sentiment.util.mark_negation` (import: `from nltk.sentiment.util import mark_negation`)

### scikit-learn ile Naive Bayes metin sınıflandırma

`MultinomialNB`'nin `alpha` parametresi additive smoothing'dir; varsayılan `alpha=1.0` = Laplace (add-1). Binary NB için `CountVectorizer(binary=True)` kullanılabilir.

```python
>>> categories = ['alt.atheism', 'soc.religion.christian',
...               'comp.graphics', 'sci.med']
>>> from sklearn.datasets import fetch_20newsgroups
>>> twenty_train = fetch_20newsgroups(subset='train',
...     categories=categories, shuffle=True, random_state=42)
>>> from sklearn.pipeline import Pipeline
>>> text_clf = Pipeline([
...     ('vect', CountVectorizer()),
...     ('tfidf', TfidfTransformer()),
...     ('clf', MultinomialNB()),
... ])

>>> text_clf.fit(twenty_train.data, twenty_train.target)
Pipeline(...)
>>> import numpy as np
>>> twenty_test = fetch_20newsgroups(subset='test',
...     categories=categories, shuffle=True, random_state=42)
>>> docs_test = twenty_test.data
>>> predicted = text_clf.predict(docs_test)
>>> np.mean(predicted == twenty_test.target)
0.8348...
```

> Kaynak: [Working With Text Data — scikit-learn 1.3](https://scikit-learn.org/1.3/tutorial/text_analytics/working_with_text_data.html) — scikit-learn tutorial (`CountVectorizer`, `TfidfTransformer`, `MultinomialNB` importları sayfada önceki adımlarda yapılıyor)

### Evaluating Classifiers

#### Confusion matrix and accuracy

Örnek: Bir resim verildiğinde, bu bir köpek mi? (+ ya da −)

![Köpek tespiti: 500 true positive, 1 false positive, 0 false negative, 499 true negative](../../../NLP/fig/nlpA_confusion_dogs.png)

| | Gold: dog (+) | Gold: not dog (−) |
|---|---|---|
| **System: dog** | TP = 500 | FP = 1 |
| **System: not dog** | FN = 0 | TN = 499 |

$$
\text{Accuracy} = \frac{TP + TN}{TP + FP + TN + FN} = \frac{500 + 499}{1000} = 0.999
$$

#### Downside of accuracy

- **Unbalanced (dengesiz) sınıflarda iyi çalışmaz.** Hep **majority class**'ı söyleyen bir sistem şanstan yüksek accuracy alır (ör. %99'u spam olmayan veride hep "not spam" demek %99 accuracy).
- Bunun yerine **precision** ve **recall** kullanıp birleşik bir ölçü hesaplarız:

$$
\text{Precision} = \frac{TP}{TP + FP}, \qquad \text{Recall} = \frac{TP}{TP + FN}
$$

![2×2 confusion matrix: system output (satır) × gold label (sütun); precision satır boyunca, recall sütun boyunca, accuracy tüm tablo üzerinden](../../../NLP/fig/nlpA_book_slp3_figB_4.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure B.4 — [Appendix B "Naive Bayes Classification" PDF](https://web.stanford.edu/~jurafsky/slp3/B.pdf)

Figür üç metriği aynı tabloda gösteriyor: precision sistemin "positive" dediği satıra, recall gerçekten positive olan sütuna bakıyor; accuracy ise köşegeni (TP + TN) tüm tabloya bölüyor. Dengesiz veride büyük bir TN sayısı accuracy'yi şişirir; precision ve recall formüllerinde ise TN hiç geçmiyor.

$$
F_1 = \frac{2PR}{P + R}
$$

- $F_1$, P ve R'nin **harmonic mean**'i: ikisinden biri düşükse $F_1$ de düşük olur (aritmetik ortalamadan daha "cezalandırıcı"). Genel hâli $F_\beta = \frac{(\beta^2+1)PR}{\beta^2 P + R}$.

#### More than 2 classes

3 sınıflı e-posta sınıflandırma (urgent, normal, spam). Satırlar sistem çıktısı, sütunlar gold label:

| System \ Gold | urgent | normal | spam |
|---|---|---|---|
| **urgent** | 8 | 10 | 1 |
| **normal** | 5 | 60 | 50 |
| **spam** | 3 | 30 | 200 |

- Precision = satır boyunca (sistemin o sınıf dediklerinin ne kadarı doğru), recall = sütun boyunca (gerçekten o sınıf olanların ne kadarını yakaladık).

$$
\text{recall}_u = \frac{8}{8+5+3} = 0.50, \quad \text{precision}_u = \frac{8}{8+10+1} = 0.42
$$

$$
\text{recall}_n = \frac{60}{10+60+30} = 0.60, \quad \text{precision}_n = \frac{60}{5+60+50} = 0.52
$$

$$
\text{recall}_s = \frac{200}{1+50+200} = 0.80, \quad \text{precision}_s = \frac{200}{3+30+200} = 0.86
$$

#### Microaveraging vs. Macroaveraging

Sınıf bazlı P/R değerlerini nasıl birleştiririz? Her sınıf için ayrı bir 2×2 (sınıf vs. diğerleri) tablo çıkar:

| Sınıf | TP | FP | Precision |
|---|---|---|---|
| Class 1: Urgent | 8 | 11 | $8/19 = 0.42$ |
| Class 2: Normal | 60 | 55 | $60/115 = 0.52$ |
| Class 3: Spam | 200 | 33 | $200/233 = 0.86$ |
| **Pooled** | 268 | 99 | — |

- **Macroaverage:** her sınıfın precision'ını hesapla, ortalamasını al — her sınıf eşit ağırlıkta:

$$
\text{macroaverage precision} = \frac{0.42 + 0.52 + 0.86}{3} = 0.60
$$

- **Microaverage:** tüm sınıfların kararlarını tek bir pooled tabloda topla, sonra hesapla — büyük sınıf (spam) domine eder:

$$
\text{microaverage precision} = \frac{268}{268 + 99} = 0.73
$$

- Küçük sınıfların performansı önemliyse **macro**, toplam karar başarısı önemliyse **micro** kullan.

scikit-learn'de `classification_report` sınıf bazlı precision/recall/F1 ile `macro avg` ve `weighted avg`'yi birlikte verir:

```python
>>> from sklearn import metrics
>>> print(metrics.classification_report(twenty_test.target, predicted,
...     target_names=twenty_test.target_names))
                        precision    recall  f1-score   support

           alt.atheism       0.95      0.80      0.87       319
         comp.graphics       0.87      0.98      0.92       389
               sci.med       0.94      0.89      0.91       396
soc.religion.christian       0.90      0.95      0.93       398

              accuracy                           0.91      1502
             macro avg       0.91      0.91      0.91      1502
          weighted avg       0.91      0.91      0.91      1502

>>> metrics.confusion_matrix(twenty_test.target, predicted)
array([[256,  11,  16,  36],
       [  4, 380,   3,   2],
       [  5,  35, 353,   3],
       [  5,  11,   4, 378]])
```

> Kaynak: [Working With Text Data — scikit-learn 1.3](https://scikit-learn.org/1.3/tutorial/text_analytics/working_with_text_data.html) — scikit-learn tutorial (bu çıktı tutorial'daki SGDClassifier pipeline'ının tahminleri içindir; tek sınıflı problemde accuracy = micro-average F1)

- Dikkat: scikit-learn'ün `confusion_matrix`'inde **satırlar gold (true), sütunlar predicted** — ders slaytındaki tablonun tersi.

### Harms of Classification

#### Representational harms

- Classifier'lar, her NLP algoritması gibi zarara yol açabilir: bir sosyal grubu küçük düşüren sistemler, ör. **negatif stereotipleri sürdürerek**.
- **Kiritchenko & Mohammad (2018):** 200 sentiment analysis sistemini, sadece isimleri farklı olan cümle çiftleri üzerinde test etti:
    - yaygın African American isimleri (ör. **Shaniqua**) vs. European American isimleri (ör. **Stephanie**),
    - *"I talked to Shaniqua yesterday"* vs. *"I talked to Stephanie yesterday"*.
- **Result:** Sistemler African American isimli cümlelere **daha düşük sentiment ve daha negatif duygu** atadı — aynı cümle, sadece isim farkıyla önyargılı sonuç.
- **Downstream harm:**
    - African American'lar hakkındaki stereotipleri sürdürür.
    - Pazarlama araştırması, ruh sağlığı çalışmaları gibi alanlarda yaygın kullanılan sentiment araçları bu kişilere farklı muamele eder.

#### Harms of censorship

- **Toxicity detection:** hate speech, abuse, harassment ve diğer toksik dil türlerini tespit eden text classification görevi; online content moderation'da yaygın.
- Toxicity classifier'ları, sadece azınlık kimliklerini **anan** ("blind", "gay" gibi) toksik olmayan cümleleri **yanlışlıkla** işaretliyor:
    - kadınlar (Park et al., 2018),
    - engelli bireyler (Hutchinson et al., 2020),
    - eşcinsel bireyler (Dixon et al., 2018; Oliva et al., 2021).
- **Downstream harms:**
    - Engelli bireylerin ve diğer grupların konuşmaları sansürlenir.
    - Bu grupların konuşmaları online'da daha az görünür olur.
    - Yazarlar algoritmalar tarafından bu kelimeleri kullanmamaya itilebilir → insanlar kendileri ya da bu gruplar hakkında daha az yazar.

#### Performance disparities

1. Text classifier'lar, veri/etiket eksikliği yüzünden dünyadaki birçok dilde **daha kötü** çalışır.
2. İngilizce gibi high-resource dillerin **varyetelerinde** bile daha kötü çalışır.
    - Örnek görev: **language identification** — NLP pipeline'ının ilk adımı ("Bu post İngilizce mi?").
    - İngilizce tespiti, African American yazarlarda (Blodgett & O'Connor, 2017) ve Hindistan'dan yazarlarda (Jurgens et al., 2017) daha kötü.

#### Harms in text classification — causes and solutions

- **Causes:**
    - Veri sorunları: NLP sistemleri training data'daki bias'ları **büyütür** (amplify).
    - Etiket sorunları: yanlış/eksik etiketler.
    - Algoritma sorunları: modelin neyi optimize etmek üzere eğitildiği.
- **Prevalence:** Aynı problemler NLP'nin her yerinde var (large language models dahil).
- **Solutions:** Genel bir çözüm/mitigation yok; ama harm mitigation aktif bir araştırma alanı ve bazı zararları ölçmek için standart benchmark'lar ve araçlar var.

### Learning goals (Week 5) — revisited

1. Describe classification tasks.
2. Understand how classification works.
3. Apply Naïve Bayes classifiers to a classification task.

### Sık yapılan hatalar / sınav tuzakları

- NB'de likelihood paydası **sınıftaki toplam token sayısı + $|V|$**, doküman sayısı değil. Prior'da ise **doküman sayısı** kullanılır.
- Test'te training'de hiç görülmemiş kelimeleri **at** (worked example'da "with"); bir sınıfta görülüp diğerinde görülmeyenler için smoothing yap.
- Binary NB'de binarization **doküman içinde**; sınıf düzeyindeki sayımlar hâlâ 1'den büyük olabilir.
- Log uzayında argmax değişmez; log-olasılıklar negatif çıkar, "en büyük" = sıfıra en yakın.
- NB generative ve **linear** bir classifier'dır (log uzayında).
- Accuracy dengesiz veride yanıltıcı; precision/recall/F1 kullan. Macro her sınıfa eşit ağırlık, micro büyük sınıflara.
- Confusion matrix'te satır/sütunun gold mu system mi olduğuna dikkat (slayt: satır = system; scikit-learn: satır = true).
- Rule-based: **high precision, low recall** (tersi değil).

### Endüstride

- **Baseline:** Her yeni text classification projesinde önce TF-IDF/BoW + `MultinomialNB` veya `ComplementNB` (dengesiz veride daha iyi) ile baseline kur; sonra transformer fine-tuning.
- **Spam filtreleri:** Paul Graham'ın "A Plan for Spam" (2002) yazısından beri Bayesian filtreler (SpamAssassin, Thunderbird) NB tabanlı.
- **Evaluation:** `sklearn.metrics.classification_report`, `ConfusionMatrixDisplay`; Hugging Face `evaluate` (`f1` ile `average="macro"`).
- **Fairness testleri:** Kiritchenko & Mohammad'ın Equity Evaluation Corpus'u, CheckList (Ribeiro et al., 2020) gibi davranışsal testler; toxicity için Jigsaw "Unintended Bias in Toxicity Classification" veri seti.

### Pratik

1. **(Slayt)** 5 dokümanlık tabloda $P(+)$, $P(-)$, $P(\text{fantastic} \mid +)$ ve $P(\text{fantastic} \mid -)$'yi add-1 ile hesapla ($|V|=6$).
    - **Cevap:** $0.6$, $0.4$, $5/58$, $1/62$.
2. **(Worked example)** "predictable with no fun" hangi sınıfa atanır?
    - **Cevap:** Negative ($6.1 \times 10^{-5} > 3.2 \times 10^{-5}$).
3. Urgent/normal/spam confusion matrix'i için micro ve macro precision?
    - **Cevap:** Micro $0.73$, macro $0.60$.
4. *"didn't like this movie, but I"* cümlesine NOT_ yöntemini uygula.
    - **Cevap:** *didn't NOT_like NOT_this NOT_movie, but I*.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 4: Naive Bayes, Text Classification, and Sentiment. <https://web.stanford.edu/~jurafsky/slp3/>
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft, August 2026), Appendix B "Naive Bayes Classification" (güncel taslakta NB bu eke taşındı; Figure B.1, B.2, B.4 buradan). <https://web.stanford.edu/~jurafsky/slp3/B.pdf>
- Mosteller, F. & Wallace, D. L. (1963). Inference in an Authorship Problem. *Journal of the American Statistical Association* 58(302), 275–309. <https://doi.org/10.1080/01621459.1963.10500849>
- Pang, B., Lee, L. & Vaithyanathan, S. (2002). Thumbs up? Sentiment Classification using Machine Learning Techniques. *EMNLP 2002*. <https://aclanthology.org/W02-1011/>
- Kiritchenko, S. & Mohammad, S. (2018). Examining Gender and Race Bias in Two Hundred Sentiment Analysis Systems. *\*SEM 2018*. <https://aclanthology.org/S18-2005/>
- Dixon, L., Li, J., Sorensen, J., Thain, N. & Vasserman, L. (2018). Measuring and Mitigating Unintended Bias in Text Classification. *AIES 2018*. <https://doi.org/10.1145/3278721.3278729>
- Blodgett, S. L. & O'Connor, B. (2017). Racial Disparity in Natural Language Processing: A Case Study of Social Media African-American English. *FAT/ML Workshop*. <https://arxiv.org/abs/1707.00061>
- Hutchinson, B. et al. (2020). Social Biases in NLP Models as Barriers for Persons with Disabilities. *ACL 2020*. <https://aclanthology.org/2020.acl-main.487/>
- scikit-learn, Working With Text Data: <https://scikit-learn.org/1.3/tutorial/text_analytics/working_with_text_data.html>
