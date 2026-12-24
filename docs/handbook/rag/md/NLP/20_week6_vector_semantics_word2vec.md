---
course: NLP
course_title: "Natural Language Processing"
title: "Week 6 (devam) — Computational Semantics: Vector Semantics, TF-IDF and Word2Vec"
language: tr
source: NLP/20_week6_vector_semantics_word2vec.md
covers:
  - "Vector semantics: distributional hypothesis (Zellig Harris), \"ongchoi\" örneği, meaning as a point in space."
  - "Term-document ve word-word (term-context) matrix; dot product, Euclidean distance ve cosine similarity."
  - "Raw frequency problemi ve iki çözüm: PMI ve TF-IDF (formüller + Shakespeare örneği)."
  - "Sparse vs dense vectors; Word2Vec skip-gram with negative sampling (SGNS): classifier, loss, SGD update'leri."
  - "Embedding özellikleri: window size, analogies (parallelogram method), historical semantics ve bias."
sections:
  - {line: 40, title: "Computational Semantics — Vector Semantics"}
  - {line: 122, title: "Word Embeddings: TF-IDF vs. Word2Vec"}
  - {line: 143, title: "Term-Document Matrix"}
  - {line: 171, title: "Word-Word Matrix (Term-Context Matrix)"}
  - {line: 187, title: "Computing Word Similarity"}
  - {line: 256, title: "Raw Frequency Count Problems — Two Solutions: PMI and TF-IDF"}
  - {line: 349, title: "Word2Vec"}
  - {line: 593, title: "Properties of Embeddings"}
  - {line: 690, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 701, title: "Endüstride"}
  - {line: 708, title: "Pratik"}
  - {line: 721, title: "Kaynaklar"}
---

## Week 6 (devam) — Computational Semantics: Vector Semantics, TF-IDF and Word2Vec

**Bu bölümde:**

- Vector semantics: distributional hypothesis (Zellig Harris), "ongchoi" örneği, meaning as a point in space.
- Term-document ve word-word (term-context) matrix; dot product, Euclidean distance ve cosine similarity.
- Raw frequency problemi ve iki çözüm: PMI ve TF-IDF (formüller + Shakespeare örneği).
- Sparse vs dense vectors; Word2Vec skip-gram with negative sampling (SGNS): classifier, loss, SGD update'leri.
- Embedding özellikleri: window size, analogies (parallelogram method), historical semantics ve bias.

> Not: Bu parça Week 6'nın "Computational Semantics" kısmından başlıyor; lexical semantics (lemma, sense, synonymy, WSD, ontology) Week 6'nın ilk yarısında.

### Computational Semantics — Vector Semantics

- **Vector Semantics (Vektör Anlambilimi):**
    - The standard approach in language processing today.
    - It handles many previously discussed issues (synonymy, similarity, unseen words) by representing word meanings based on their contexts.
- **Key idea — distributional hypothesis:**
    - "If A and B have almost identical environments, we say that they are synonyms." — Zellig Harris (1954)
    - Core concept: words appearing in similar contexts often have similar meanings.

#### Example: What does "ongchoi" mean?

- **Sentences observed:**
    - *Ong choi is delicious sautéed with garlic.*
    - *Ong choi is superb over rice.*
    - *Ong choi leaves with salty sauces.*
- **Other contexts we have also seen:**
    - *... spinach sautéed with garlic over rice*
    - *Chard stems and leaves are delicious*
    - *Collard greens and other salty leafy greens*
- **Inference (Çıkarım):** Based on contexts like *leaves*, *delicious*, *sautéed*, we conclude that "ongchoi" is likely a leafy green vegetable, similar to spinach, chard, or collard greens.
- **Conclusion:** Ongchoi = **water spinach** (su ıspanağı; Çince 空心菜, Filipince *kangkong*, Vietnamca *rau muống*).
- **Why it works:**
    - **Distributional semantics:** words that occur in similar environments (e.g., *delicious*, *sautéed*, *leaves*) tend to have related meanings.
    - This approach makes it possible to understand new or unknown words using their context — tıpkı bizim bilmediğimiz bir kelimeyi cümleden tahmin etmemiz gibi.

#### Idea 1: Define meaning by linguistic distribution

- **Linguistic distribution:** the set of contexts that a word occurs in.
- The meaning of a word is defined by its distribution in language use — its neighboring words or grammatical environments (bağlam).
- Words with similar distributions (benzer dağılımlar) have similar meanings.

#### Idea 2: Meaning as a point in space

- Words can be represented as points in a high-dimensional space using vectors.
- Each dimension captures specific contextual or affective information (ör. Osgood'un valence / arousal / dominance boyutları — bir kelime 3 boyutlu uzayda bir nokta olur).
- **Large sparse vectors:** in real data each word is a vector of its contexts, where each dimension corresponds to a specific context word:

| | surf | football | water | ball | volleyball |
|---|---|---|---|---|---|
| w1 | 1 | 0 | 1 | 1 | 0 |
| w2 | 0 | 1 | 0 | 1 | 1 |

- **Application:**
    - Similar vectors indicate similar meanings.
    - Helps in clustering words based on semantic relationships.


#### Semantic Space

![Semantic space: olumlu (yeşil), olumsuz (kırmızı) ve function word'ler (mavi) ayrı kümelerde](../../../NLP/fig/nlpB_semantic_space.png)

- A **semantic space** is a high-dimensional representation where similar words are positioned near each other based on their meanings ("similar words are nearby in semantic space").
- **How it works:**
    - Built automatically by analyzing which words appear nearby in large text corpora (metin koleksiyonları).
    - Words with similar contexts (bağlamlar) are represented as close points in the space.
- **Applications:**
    - **Sentiment analysis:** grouping words by sentiment helps detect tone in text (e.g., positive vs. negative reviews). Şekilde *good, nice, wonderful* bir arada; *bad, worst, dislike* başka köşede; *to, by, that* gibi function word'ler ayrı bir kümede.
    - **Word embeddings (kelime vektörleri):** models like Word2Vec or GloVe use semantic spaces to represent words in NLP.

#### What is an embedding?

- **Embedding (gömme):** representing words as vectors in a multi-dimensional space — words are "embedded" into the space.
- This is the standard way to represent word meanings in modern NLP: every modern NLP algorithm uses embeddings as the representation of word meaning.

#### Why use vectors?

- **Problem with words alone:** in traditional systems, a feature is a *word identity*.
    - Example in sentiment analysis — Feature 5: *"The previous word was 'terrible'."*
    - This requires the exact same word to be in training and test. If *terrible* does not appear in the test set (ama *awful* geçiyorsa), the system fails to generalize.
- **With embeddings:** the feature is a word vector.
    - Training data: *terrible* → vector `[35, 22, 17, ...]`
    - Test data: *awful* → a similar vector `[34, 21, 14, ...]`
    - Result: the system generalizes from similar vectors, even if *awful* wasn't seen during training. **We can generalize to similar but unseen words.**

#### Word vectors — lots of design decisions

- **How do you define context?**
    - Co-occurrence — what window size?
    - Occurrence with similar words?
- **How to measure similarity between two words?**
    - Euclidean distance? Cosine similarity?

### Word Embeddings: TF-IDF vs. Word2Vec

İki tip embedding göreceğiz; ikisi de çok kullanışlı ve iyi birer baseline.

- **TF-IDF (Term Frequency – Inverse Document Frequency):**
    - Geleneksel bir yöntemdir; information retrieval'ın "golden tool"u.
    - **Sparse vectors (seyrek vektörler):** kelimeler, yakınında geçen kelimelerin sayımlarıyla (counts) temsil edilir.
    - Çok sık geçen "the", "ve", "bir" gibi kelimelerin ağırlığını azaltır, belirleyici kelimelere önem verir.
- **Word2Vec:**
    - Modern bir yöntemdir ve **dense vectors (yoğun vektörler)** kullanır.
    - Nasıl çalışır: bir kelimenin başka bir kelimenin yakınında görünüp görünmeyeceğini tahmin eden bir classifier eğitilir; temsil bu classifier'ın ağırlıklarından gelir.
    - Örnek: $\vec{king} - \vec{man} + \vec{woman} \approx \vec{queen}$ gibi ilişkileri vektörlerle ifade eder.

| | TF-IDF | Word2Vec |
|---|---|---|
| Vektör tipi | Sparse, uzun ($\vert V\vert$ = 20K–50K) | Dense, kısa (50–1000) |
| Nasıl elde edilir | Sayım + ağırlıklandırma | Classifier eğitimi (self-supervised) |
| Ne yakalar | Kelime/doküman frekansı | Bağlam ve kelime ilişkileri, synonymy |
| Tipik kullanım | Arama motorları, IR, baseline sınıflandırma | Downstream NLP görevlerinde feature, benzerlik, analoji |


### Term-Document Matrix

- Each document is represented by a vector of words: *how many times does a specific word appear in each document?*

| | As You Like It | Twelfth Night | Julius Caesar | Henry V |
|---|---|---|---|---|
| battle | 1 | 0 | 7 | 13 |
| good | 114 | 80 | 62 | 89 |
| fool | 36 | 58 | 1 | 4 |
| wit | 20 | 15 | 2 | 3 |

- **Sütunlar = doküman vektörleri.** Ör. *As You Like It* = `[1, 114, 36, 20]`.

#### Visualizing document vectors

![Dokümanlar battle ve fool boyutlarında: komediler fool ekseninde, tarihî oyunlar battle ekseninde](../../../NLP/fig/nlpB_doc_vectors_2d.png)

- 2-dimension representation (sadece *fool* ve *battle* boyutları):
    - Comedies (*As You Like It* `[36,1]`, *Twelfth Night* `[58,0]`) are close in space because they share similar vocabulary.
    - *Henry V* `[4,13]` and *Julius Caesar* `[1,7]` differ significantly due to historical and battle-related terms.
- **Vectors are the basis of information retrieval:** iki komedinin vektörleri birbirine benzer, diğer ikisinden farklı.

#### Words can be vectors of documents

- **Satırlar = kelime vektörleri.** Words can also be represented as vectors based on their document occurrences:
    - *battle* is "the kind of word that occurs in *Julius Caesar* and *Henry V*" — strongly associated with historical themes.
    - *fool* is "the kind of word that occurs in comedies, especially *Twelfth Night*".

### Word-Word Matrix (Term-Context Matrix)

- More common than term-document: instead of documents, words are compared based on their contextual co-occurrences (hangi kelimelerle, ör. ±4 kelimelik bir pencerede, sık geçtiği).
- Two words are similar in meaning if their context vectors are similar.

| | aardvark | ... | computer | data | result | pie | sugar | ... |
|---|---|---|---|---|---|---|---|---|
| cherry | 0 | ... | 2 | 8 | 9 | 442 | 25 | ... |
| strawberry | 0 | ... | 0 | 0 | 1 | 60 | 19 | ... |
| digital | 0 | ... | 1670 | 1683 | 85 | 5 | 4 | ... |
| information | 0 | ... | 3325 | 3982 | 378 | 5 | 13 | ... |

![digital ve information vektörleri computer–data düzleminde aynı yönü gösteriyor](../../../NLP/fig/nlpB_word_vectors_2d.png)

- *digital* and *information* often co-occur with similar words like *computer* and *data*, indicating semantic similarity; *cherry* and *strawberry* ise *pie* ve *sugar* ile birlikte geçiyor.

### Computing Word Similarity

Amaç: iki kelimenin embedding uzayındaki vektörlerine bakarak ne kadar anlamsal olarak ilişkili (semantically related) olduklarını ölçmek.

#### Dot product

$$
\text{dot product}(\mathbf{v}, \mathbf{w}) = \mathbf{v} \cdot \mathbf{w} = \sum_{i=1}^{N} v_i w_i = v_1 w_1 + v_2 w_2 + \dots + v_N w_N
$$

- Multiplies corresponding dimensions of two vectors and sums the results; outputs a **scalar** value.
- **Why dot product?**
    - Produces a large value when two vectors have large values in the same dimensions.
    - Example: *cat* and *dog* have similar contexts and thus similar vectors → büyük dot product; *classroom* farklı yönde.
- **Problem — favors long vectors:**
    - Vektör uzunluğu $|\mathbf{v}| = \sqrt{\sum_i v_i^2}$. Frequent words (*the*, *and*, *of*) have long vectors because they co-occur with everything → they get a high dot product with most words and are considered "similar" even though they are not.
    - **Solution:** normalize the dot product by the vector lengths → cosine similarity.

#### Why not Euclidean distance?

- Measures the straight-line distance between two vectors.
- **Issue:** it does not work well if even one dimension is extreme — tek bir boyuttaki büyük bir değer (ya da sadece vektör uzunluğu farkı) mesafeyi bozar. Aynı yönü gösteren ama biri sık, biri seyrek geçen iki kelime Euclidean'a göre "uzak" görünür.

#### Normalized dot product — Cosine

$$
\text{cosine}(\vec{v}, \vec{w}) = \frac{\vec{v} \cdot \vec{w}}{|\vec{v}|\,|\vec{w}|} = \frac{\sum_{i=1}^{N} v_i w_i}{\sqrt{\sum_{i=1}^{N} v_i^2}\,\sqrt{\sum_{i=1}^{N} w_i^2}}
$$

- Bu aslında iki vektör arasındaki açının kosinüsü, çünkü $\mathbf{a} \cdot \mathbf{b} = |\mathbf{a}||\mathbf{b}|\cos\theta \Rightarrow \frac{\mathbf{a} \cdot \mathbf{b}}{|\mathbf{a}||\mathbf{b}|} = \cos\theta$.
- Değer aralığı:
    - **+1:** vectors point in the same direction (high similarity).
    - **0:** vectors are orthogonal (no similarity).
    - **−1:** vectors point in opposite directions.
    - Raw frequency (ve TF-IDF/PPMI) değerleri negatif olamayacağı için term-term matrix vektörlerinde cosine **0–1** arasındadır.
- **Eliminates length bias:** normalizes vector lengths, so frequent words with long vectors are no longer favored.
- **Angle-based metric:** measures similarity based on direction, not magnitude.

#### Example

| | pie | data | computer |
|---|---|---|---|
| cherry | 442 | 8 | 2 |
| digital | 5 | 1683 | 1670 |
| information | 5 | 3982 | 3325 |

$$
\cos(\text{cherry}, \text{information}) = \frac{442 \cdot 5 + 8 \cdot 3982 + 2 \cdot 3325}{\sqrt{442^2 + 8^2 + 2^2}\,\sqrt{5^2 + 3982^2 + 3325^2}} \approx .018
$$

$$
\cos(\text{digital}, \text{information}) = \frac{5 \cdot 5 + 1683 \cdot 3982 + 1670 \cdot 3325}{\sqrt{5^2 + 1683^2 + 1670^2}\,\sqrt{5^2 + 3982^2 + 3325^2}} \approx .996
$$

![Cosine'ın görselleştirilmesi: cherry pie ekseninde, digital ve information computer ekseninde neredeyse aynı yönde](../../../NLP/fig/nlpB_cosine_visual.png)

- *digital* ve *information* arasındaki açı çok küçük (cos ≈ 1); *cherry* ile *information* neredeyse dik (cos ≈ 0). *information* çok daha uzun bir vektör olsa da cosine bundan etkilenmiyor.

```python
>>> from sklearn.metrics.pairwise import cosine_similarity
>>> X = [[0, 0, 0], [1, 1, 1]]
>>> Y = [[1, 0, 0], [1, 1, 0]]
>>> cosine_similarity(X, Y)
array([[0.   , 0.   ],
       [0.577, 0.816]])
```

> Kaynak: [cosine_similarity — scikit-learn documentation](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html) — scikit-learn 1.10.0, Examples bölümü

### Raw Frequency Count Problems — Two Solutions: PMI and TF-IDF

- The vectors above represent each cell by raw word frequencies. Having two related words frequently occur together is useful...
- ...however, frequent words like *the*, *an*, *it* dominate the numbers and they provide little context-specific information. Raw frequency favors frequent words and reduces the relevance of meaningful terms.
- Soru: frekans sayımlarını *the, a, an, it* tarafından domine edilmeden nasıl kullanırız? İki çözüm: **PMI** ve **TF-IDF**.

#### PMI — Pointwise Mutual Information

$$
\text{PMI}(w_1, w_2) = \log_2 \frac{P(w_1, w_2)}{P(w_1)\,P(w_2)}
$$

- $P(w_1, w_2)$: iki kelimenin birlikte (aynı pencerede) gözlenme olasılığı; $P(w_1)P(w_2)$: bağımsız olsalardı beklenen birlikte görülme olasılığı.
- Measures the association between two words: does *good* appear with *great* more often than we would expect by chance? PMI > 0 ise beklenenden sık, < 0 ise beklenenden seyrek birlikte geçiyorlar.
- PMI favors contextually meaningful co-occurrences, but it **relies on counts** — again problems with sparsity and overconfidence on training data (nadir kelime çiftlerinde PMI aşırı büyük çıkar; negatif değerler de güvenilmez).
- Pratikte **PPMI (Positive PMI)** kullanılır: $\text{PPMI}(w_1, w_2) = \max(\text{PMI}(w_1, w_2), 0)$ (SLP3, Appendix J).

#### TF-IDF

TF-IDF value for word $t$ in document $d$ answers: *is word $t$ more common in document $d$ than in other documents?*

$$
w_{t,d} = \text{tf}_{t,d} \times \text{idf}_t
$$

- **TF = Term Frequency:** how many times does the word occur in document $d$? Raw counts are acceptable:

$$
\text{tf}_{t,d} = \text{count}(t, d)
$$

- ...though raw counts again favor frequent words too much, so we squash them with a log:

$$
\text{tf}_{t,d} =
\begin{cases}
1 + \log_{10} \text{count}(t, d) & \text{if } \text{count}(t, d) > 0 \\
0 & \text{otherwise}
\end{cases}
$$

- **Document frequency ($\text{df}_t$):** the number of documents $t$ occurs in.
    - Not the same as **collection frequency** (total count of $t$ across all documents)!
    - "Romeo" is very distinctive for one Shakespeare play:

| | Collection Frequency | Document Frequency |
|---|---|---|
| Romeo | 113 | 1 |
| action | 113 | 31 |

- **Inverse document frequency (idf):**

$$
\text{idf}_t = \log_{10}\left(\frac{N}{\text{df}_t}\right)
$$

- $N$ = total number of documents in the collection. idf is higher if a term appears in fewer documents; words like *the*, *an* get very low idf. A term that occurs in every document gets $\text{idf} = \log_{10} 1 = 0$.

#### Final TF-IDF weighted value — Shakespeare example

Raw counts (yukarıdaki term-document matrix) → tf-idf ($N = 37$ Shakespeare oyunu):

| | As You Like It | Twelfth Night | Julius Caesar | Henry V |
|---|---|---|---|---|
| battle | 0.246 | 0 | 0.454 | 0.520 |
| good | 0 | 0 | 0 | 0 |
| fool | 0.030 | 0.033 | 0.0012 | 0.0019 |
| wit | 0.085 | 0.081 | 0.048 | 0.054 |

- *good* her oyunda geçtiği için $\text{idf} = \log_{10}(37/37) = 0$ → tüm satır sıfır. Raw count'ta en büyük satır olan *good*, tf-idf'te bilgisiz olduğu için tamamen siliniyor.
- Kontrol: *battle*, *As You Like It*: $\text{tf} = 1 + \log_{10} 1 = 1$, $\text{idf} = \log_{10}(37/21) = 0.246$ → $0.246$. *Henry V*: $(1 + \log_{10} 13) \times 0.246 \approx 0.520$.

```python
>>> from sklearn.feature_extraction.text import TfidfVectorizer
>>> corpus = [
...     'This is the first document.',
...     'This document is the second document.',
...     'And this is the third one.',
...     'Is this the first document?',
... ]
>>> vectorizer = TfidfVectorizer()
>>> X = vectorizer.fit_transform(corpus)
>>> vectorizer.get_feature_names_out()
array(['and', 'document', 'first', 'is', 'one', 'second', 'the', 'third',
       'this'], ...)
>>> print(X.shape)
(4, 9)
```

> Kaynak: [TfidfVectorizer — scikit-learn documentation](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html) — scikit-learn 1.10.0, Examples bölümü

- Dikkat: scikit-learn'ün varsayılan formülü ders formülünden farklı. `smooth_idf=True` iken $\text{idf}(t) = \ln\frac{1 + n}{1 + \text{df}(t)} + 1$ kullanır (doğal log, +1 smoothing) ve tf raw count'tur (`sublinear_tf=True` verirsen $1 + \ln(\text{tf})$ olur); sonra her doküman vektörü L2-normalize edilir ([scikit-learn User Guide, Tf–idf term weighting](https://scikit-learn.org/stable/modules/feature_extraction.html)). Sınavda elle hesaplarken dersin $\log_{10}$ formülünü kullan.

### Word2Vec

#### Sparse vs. dense vectors

- **Sparse vectors** (e.g., TF-IDF, PMI):
    - Long: $|V|$ = 20K–50K (vocabulary size).
    - Most elements are zero.
    - Difficult to use in machine learning due to high dimensionality and sparsity.
- **Dense vectors** (e.g., Word2Vec):
    - Short: typically 50–1000 dimensions.
    - Most elements are non-zero.
- **Why dense vectors work better:**
    - Short vectors are easier to use as features in machine learning (daha az ağırlık öğrenilir).
    - Dense vectors may generalize better than explicit counts.
    - **Capture synonymy better:** in sparse vectors *car* and *automobile* are separate dimensions, so a context word that co-occurs with *car* tells nothing about *automobile*; dense vectors group them together.
    - **In practice, they work better** in real-world NLP tasks like text classification, clustering, and machine translation.

#### Common methods for dense vectors

- **Neural language model–inspired models:**
    - **Word2Vec** — methods: **skip-gram** (hedef kelimeden context'i tahmin et) and **CBOW** (Continuous Bag of Words; context'ten hedef kelimeyi tahmin et) (Mikolov et al., 2013a; 2013b).
    - **GloVe** — learns embeddings from global word co-occurrence counts (a weighted least-squares factorization of the log co-occurrence matrix) (Pennington, Socher & Manning, 2014).
- **Matrix factorization:** Singular Value Decomposition (**SVD**) → Latent Semantic Analysis (**LSA**).
- **Alternative to these "static embeddings": contextual embeddings** (ELMo, BERT):
    - Compute distinct embeddings for a word *in its context* — separate embeddings for each token of a word.
    - Example: *bank* in "river bank" vs. "financial bank" gets distinct embeddings. Static embedding'de (Word2Vec) *bank* için tek bir vektör vardır.
- **Static embeddings to download and use:** [Word2Vec (Mikolov et al.)](https://code.google.com/archive/p/word2vec/), [GloVe (Pennington, Socher, Manning)](https://nlp.stanford.edu/projects/glove/).

![Mikolov et al. (2013a)'nın iki mimarisi: CBOW context kelimelerinin (w(t-2)...w(t+2)) toplamından w(t)'yi tahmin ediyor; Skip-gram w(t)'den çevresindeki kelimeleri tahmin ediyor.](../../../NLP/fig/nlpB_paper_mikolov2013a_fig1.png)

> Figür: Mikolov et al. (2013a), *Efficient Estimation of Word Representations in Vector Space*, Figure 1 — [arXiv:1301.3781](https://arxiv.org/abs/1301.3781)

- Figürde soldaki **CBOW**, pencere içindeki context vektörlerini toplayıp (SUM) ortadaki kelimeyi tahmin ediyor; sağdaki **Skip-gram** tam tersini yapıyor. İkisinde de gizli (non-linear) katman yok — sadece bir projection katmanı; Word2Vec'i hızlı yapan şey bu.

- GloVe'un objective'i, co-occurrence sayısı $X_{ij}$'nin logaritmasını iki vektörün dot product'ıyla yaklaşık olarak modelleyen **ağırlıklı** bir least-squares:

$$
J = \sum_{i,j=1}^{|V|} f(X_{ij}) \left( w_i^{\top} \tilde{w}_j + b_i + \tilde{b}_j - \log X_{ij} \right)^2,
\qquad
f(x) =
\begin{cases}
(x / x_{\max})^{\alpha} & x < x_{\max} \\
1 & \text{otherwise}
\end{cases}
$$

- $w_i$: kelime vektörü, $\tilde{w}_j$: context vektörü, $b_i, \tilde{b}_j$: bias'lar; paper'da $\alpha = 3/4$ ve $x_{\max} = 100$. $f$, hiç birlikte geçmeyen çiftleri ($X_{ij} = 0$) yok sayar ve çok sık çiftlerin ("of the") loss'u domine etmesini engeller.

![GloVe ağırlık fonksiyonu f(X_ij): x_max'a kadar (x/x_max)^(3/4) ile artıyor, sonra 1'de sabit kalıyor.](../../../NLP/fig/nlpB_paper_pennington2014_fig1.png)

> Figür: Pennington, Socher & Manning (2014), *GloVe: Global Vectors for Word Representation*, Figure 1 — [ACL Anthology D14-1162](https://aclanthology.org/D14-1162/)

#### Word2Vec — the idea

- **Popular embedding method:** very fast to train, and can be trained to represent things other than words (e.g., **Prot2Vec** — protein vectors for finding similarities).
- Word2Vec has various training options; we focus on **skip-gram with negative sampling (SGNS)**.
- **Instead of counting** how often each word $w$ occurs near *apricot*, **train a binary classifier**: "Is $w$ likely to show up near *apricot*?"
    - We do not actually care about this task; we use the **learned classifier weights as the word embeddings**.
    - Example: if *peach* and *fruit* frequently appear near *apricot*, the model learns similar embeddings for these words.
- **Self-supervision:** a word $c$ that occurs near *apricot* in the corpus counts as the gold label for the question "Is word $c$ likely to show up near *apricot*?" — no need for human labels. Fikir Bengio et al. (2003) ve Collobert et al. (2011)'den: running text'teki bir sonraki kelime supervision sinyali olarak kullanılabilir.
- **Simpler than neural network language models:**
    - Binary classification instead of next-word prediction over the whole vocabulary.
    - Simpler architecture: a logistic regression classifier instead of a multi-layer neural network with hidden layers.

#### Approach: predict if candidate word $c$ is a neighbor

1. Treat the target word $t$ and a neighboring context word $c$ as **positive examples** — e.g., (*apricot*, *jam*) from "a tablespoon of apricot jam".
2. Randomly sample other words in the lexicon to get **negative examples** — e.g., (*apricot*, *aardvark*).
3. Use **logistic regression** to train a classifier to distinguish the two cases.
4. Use the **learned weights as the embeddings**.

#### Reminder: logistic regression for one observation $x$

- Input observation: vector $x = [x_1, x_2, \dots, x_n]$
- Weights: one per feature: $w = [w_1, w_2, \dots, w_n]$
- Output: a predicted class $\hat{y} \in \{0, 1\}$ (multinomial logistic regression: $\hat{y} \in \{0, 1, 2, 3, 4\}$)
- **Training:** learn weights $w$ and bias $b$ using stochastic gradient descent (rastgele gradyan inişi) and cross-entropy loss (çapraz entropi kaybı).
- **Test:** given a test example $x$, compute $p(y \mid x)$ using the learned $w$ and $b$, and return whichever label ($y = 1$ or $y = 0$) has higher probability.

#### Skip-gram training data

Assume a ±2 word window, given the training sentence:

```text
...lemon, a [tablespoon of  apricot  jam,  a] pinch...
             c1         c2  [target] c3    c4
```

- **Goal:** train a classifier that is given a candidate (word, context) pair — (*apricot*, *jam*), (*apricot*, *aardvark*), ... — and assigns each pair a probability $P(+ \mid w, c)$ and $P(- \mid w, c)$.

#### How to get probabilities? Turning dot products into probabilities

- Let's say we have embedding vectors for each word. Two vectors are similar if they have a high dot product: $\text{sim}(w, c) \approx w \cdot c$.
- Cosine is a normalized dot product, but it is still not a probability between 0 and 1. So we use the **sigmoid function** from logistic regression:

$$
P(+ \mid w, c) = \sigma(c \cdot w) = \frac{1}{1 + \exp(-c \cdot w)}
$$

$$
P(- \mid w, c) = 1 - P(+ \mid w, c) = \sigma(-c \cdot w) = \frac{1}{1 + \exp(c \cdot w)}
$$

- $w$: target word'ün embedding'i, $c$: context word'ün embedding'i, $\sigma$: sigmoid.

#### How the skip-gram classifier computes $P(+ \mid w, c_{1:L})$

- This function is computed for every context word in the window.
- We assume **independence between context words** and multiply the probabilities to get a combined probability:

$$
P(+ \mid w, c_{1:L}) = \prod_{i=1}^{L} \sigma(c_i \cdot w)
\qquad
\log P(+ \mid w, c_{1:L}) = \sum_{i=1}^{L} \log \sigma(c_i \cdot w)
$$

#### Skip-gram summary

- A probabilistic classifier, given a test target word $w$ and its context window of $L$ words $c_{1:L}$...
- ...estimates the probability that $w$ occurs in this window, based on the similarity (dot product) of the embeddings of $w$ and $c_{1:L}$.
- To compute this, we need embeddings for all the words in the vocabulary.

#### Embeddings for target and context words: $W$ and $C$

![θ parametreleri: W (target words) ve C (context & noise words) matrisleri üst üste, toplam 2|V| satır](../../../NLP/fig/nlpB_w2v_theta.png)

- We need **two embedding sets** for each word: one as a target word, one as a context word.
    - $W$: embedding matrix for target words ($|V| \times d$).
    - $C$: embedding matrix for context (and noise) words ($|V| \times d$).
- Learning $W$ and $C$: train both matrices simultaneously; tüm parametreler $\theta = [W; C]$, yani $2|V| \times d$.

#### Word2Vec — learning the embeddings

- **Initialization:** start with random embedding vectors for each word.
- **Iterative adjustment:** iteratively shift the embeddings so that each word $w$ becomes more similar to the words in its surrounding window.
- Example: target = *apricot*, context words $c_1..c_4$ = *tablespoon, of, jam, a*.

| positive examples + (t, c) | negative examples − (t, c) | |
|---|---|---|
| apricot, tablespoon | apricot, aardvark | apricot, seven |
| apricot, of | apricot, my | apricot, forever |
| apricot, jam | apricot, where | apricot, dear |
| apricot, a | apricot, coaxial | apricot, if |

#### Noise words (negative sampling)

- For each positive context word example, we select $k$ negative examples ("noise words"). In the example above $k = 2$ (4 positive → 8 negative).
- The negative context words are chosen randomly according to their (weighted) **unigram frequency**. The only constraint: they cannot be the target word (*apricot*).
- Pratikte (Mikolov et al., 2013b) unigram olasılığı $\alpha = 0.75$ üssüyle yumuşatılır, böylece nadir kelimeler biraz daha sık seçilir:

$$
P_\alpha(w) = \frac{\text{count}(w)^\alpha}{\sum_{w'} \text{count}(w')^\alpha}, \quad \alpha = 0.75
$$

- This keeps a balance between positive and negative samples during training.

#### Learning goal and the loss function for one $w$

- Given the positive and negative training instances and an initial set of embeddings, adjust the vectors to:
    - **Maximize** the similarity of target–context pairs $(w, c_{pos})$ drawn from the positive data → embeddings move closer.
    - **Minimize** the similarity of $(w, c_{neg})$ pairs drawn from the negative data → embeddings move apart.

$$
\begin{aligned}
L_{CE} &= -\log\left[P(+ \mid w, c_{pos}) \prod_{i=1}^{k} P(- \mid w, c_{neg_i})\right] \\
&= -\left[\log P(+ \mid w, c_{pos}) + \sum_{i=1}^{k} \log P(- \mid w, c_{neg_i})\right] \\
&= -\left[\log P(+ \mid w, c_{pos}) + \sum_{i=1}^{k} \log\left(1 - P(+ \mid w, c_{neg_i})\right)\right] \\
&= -\left[\log \sigma(c_{pos} \cdot w) + \sum_{i=1}^{k} \log \sigma(-c_{neg_i} \cdot w)\right]
\end{aligned}
$$

- Bunu şöyle düşün: ilk terim "gerçek komşuya yüksek olasılık ver", toplam terimi "uydurma komşulara düşük olasılık ver" diyor.

#### Learning the classifier with SGD

- How do we learn the embeddings? With **stochastic gradient descent (SGD)**, just like logistic regression:
    - Make the positive pairs more likely: target $w$ more similar to $c_{pos}$.
    - Make the negative pairs less likely: $w$ less similar to $c_{neg}$.
    - For each training example, update the embeddings of $w$, $c_{pos}$ and the $c_{neg}$'s; repeat over the entire training set.

![Bir SGD adımının sezgisi: apricot ile jam yakınlaşıyor, apricot ile matrix / Tolstoy uzaklaşıyor](../../../NLP/fig/nlpB_w2v_sgd_step.png)

- **Reminder — gradient descent.** At each step:
    - **Direction:** move in the reverse direction of the gradient of the loss function (so the loss decreases).
    - **Magnitude:** move by the value of the gradient $\frac{\partial}{\partial w} L(f(x; w), y)$, weighted by a learning rate $\eta$ (öğrenme oranı). A higher learning rate means $w$ moves faster.

$$
w^{t+1} = w^{t} - \eta \frac{\partial}{\partial w} L(f(x; w), y)
$$

#### Update equations in SGD

After taking the partial derivatives of $L_{CE}$ with respect to $c_{pos}$, $c_{neg}$ and $w$, start with randomly initialized $C$ and $W$ matrices and incrementally update:

$$
c_{pos}^{t+1} = c_{pos}^{t} - \eta\left[\sigma(c_{pos}^{t} \cdot w^{t}) - 1\right] w^{t}
$$

- Moves $c_{pos}$ closer to $w$ when their similarity is too low ($\sigma - 1 < 0$ olduğu için $w$ yönünde eklenir).

$$
c_{neg}^{t+1} = c_{neg}^{t} - \eta\left[\sigma(c_{neg}^{t} \cdot w^{t})\right] w^{t}
$$

- Moves $c_{neg}$ farther from $w$ when their similarity is too high.

$$
w^{t+1} = w^{t} - \eta\left[\left(\sigma(c_{pos} \cdot w^{t}) - 1\right) c_{pos} + \sum_{i=1}^{k} \sigma(c_{neg_i} \cdot w^{t})\, c_{neg_i}\right]
$$

- Adjusts $w$ to become more similar to $c_{pos}$ and less similar to the $c_{neg}$'s.

#### Two sets of embeddings

- SGNS learns two separate embedding matrices: **target embeddings $W$** (e.g., *apricot* as a target) and **context embeddings $C$** (e.g., *jam* as a context).
- After learning, it is common to just add them together and represent word $i$ as $w_i + c_i$ (ya da sadece $W$'yu kullanmak da yaygın).
- This unified embedding is then used in downstream tasks like text classification or clustering.

#### Summary: how to learn word2vec embeddings

1. Start with $|V|$ random $d$-dimensional vectors as initial embeddings.
2. Train a classifier based on embedding similarity:
    - Take a corpus and take pairs of words that co-occur as **positive examples** (*apricot*, *jam*).
    - Take pairs of words that don't co-occur as **negative examples** (*apricot*, *aardvark*).
    - Train the classifier to distinguish these by slowly adjusting all the embeddings (with SGD) to improve classifier performance.
3. **Throw away the classifier code and keep the embeddings.**

Gensim ile SGNS eğitmek (`sg=1` skip-gram, `negative=k` noise word sayısı, `ns_exponent=0.75` yukarıdaki $\alpha$, `window` = context window):

```python
>>> from gensim.test.utils import common_texts
>>> from gensim.models import Word2Vec
>>>
>>> model = Word2Vec(sentences=common_texts, vector_size=100, window=5, min_count=1, workers=4)
>>> model.save("word2vec.model")
```

```python
>>> vector = model.wv['computer']  # get numpy vector of a word
>>> sims = model.wv.most_similar('computer', topn=10)  # get other similar words
```

> Kaynak: [models.word2vec — Word2vec embeddings (Gensim)](https://radimrehurek.com/gensim/models/word2vec.html) — gensim 4.4.0, "Usage examples". Dokümana göre `sg` "1 for skip-gram; otherwise CBOW", `negative` "how many noise words should be drawn (usually between 5-20)", `ns_exponent` varsayılanı 0.75.

### Properties of Embeddings

#### Neighbor window size

- **Small windows ($C = \pm 2$):** nearest words are **syntactically similar** words in the same taxonomy.
    - *Hogwarts* → nearest neighbors are other fictional schools: *Sunnydale, Evernight, Blandings*.
- **Large windows ($C = \pm 5$):** nearest words are related words in the same **semantic field**.
    - *Hogwarts* → nearest neighbors are from the Harry Potter world: *Dumbledore, half-blood, Malfoy*.

#### Analogical relations — the parallelogram method

![Parallelogram: apple→tree ile grape→vine aynı ofset vektörü](../../../NLP/fig/nlpB_parallelogram.png)

- The classic **parallelogram model** of analogical reasoning (Rumelhart & Abrahamson, 1973).
- To solve "*apple* is to *tree* as *grape* is to ___": add $\vec{tree} - \vec{apple}$ to $\vec{grape}$ → *vine*.
- The parallelogram method can solve analogies with both sparse and dense embeddings (Turney & Littman, 2005; Mikolov et al., 2013b):
    - $\vec{king} - \vec{man} + \vec{woman}$ is close to $\vec{queen}$ ("*man* is to *king* as *woman* is to ___").
    - $\vec{Paris} - \vec{France} + \vec{Italy}$ is close to $\vec{Rome}$ ("*France* is to *Paris* as *Italy* is to ___").

![Skip-gram vektörlerinin (1000 boyut) 2B PCA projeksiyonu: her ülkeden başkentine giden ok yaklaşık aynı yön ve uzunlukta (China→Beijing, Turkey→Ankara, France→Paris ...).](../../../NLP/fig/nlpB_paper_mikolov2013b_fig2.png)

> Figür: Mikolov et al. (2013b), *Distributed Representations of Words and Phrases and their Compositionality*, Figure 2 — [arXiv:1310.4546](https://arxiv.org/abs/1310.4546)

- Figürde model eğitim sırasında "başkent" kavramı hakkında hiçbir etiket görmedi; ülke→başkent ofsetinin neredeyse sabit olması tamamen co-occurrence'tan öğrenildi. *Paris − France + Italy ≈ Rome* bu yüzden çalışıyor.
- Formal olarak: $\hat{b}^{*} = \arg\max_{x} \cos(x, \vec{b} - \vec{a} + \vec{a^{*}})$ (ve $a$, $b$, $a^*$ kelimelerinin kendisi aday listesinden çıkarılır).
- This leverages the geometric structure of embeddings: aynı ilişki (cinsiyet, başkent-ülke) uzayda yaklaşık aynı ofset vektörüyle temsil ediliyor.


![GloVe embedding space: man→woman, king→queen, uncle→aunt, heir→heiress gibi çiftlerde paralel ofsetler](../../../NLP/fig/nlpB_glove_space.png)

#### Problems with the parallelogram method

- It only seems to work for frequent words, small distances and certain relations (relating countries to capitals, or parts of speech), but not others (Linzen, 2016; Gladkova et al., 2016; Ethayarajh et al., 2019).
- Struggles with less frequent words and complex or abstract relationships.
- Understanding analogy is an open area of research (Peterson et al., 2020).

Gensim'de analoji ve benzerlik sorguları:

```python
>>> result = word_vectors.most_similar(positive=['woman', 'king'], negative=['man'])
>>> most_similar_key, similarity = result[0]  # look at the first match
>>> print(f"{most_similar_key}: {similarity:.4f}")
queen: 0.7699
>>>
>>> # Use a different similarity measure: "cosmul".
>>> result = word_vectors.most_similar_cosmul(positive=['woman', 'king'], negative=['man'])
>>> most_similar_key, similarity = result[0]  # look at the first match
>>> print(f"{most_similar_key}: {similarity:.4f}")
queen: 0.8965
>>>
>>> print(word_vectors.doesnt_match("breakfast cereal dinner lunch".split()))
cereal
```

> Kaynak: [models.keyedvectors — Store and query word vectors (Gensim)](https://radimrehurek.com/gensim/models/keyedvectors.html) — gensim 4.4.0, "What can I do with word vectors?" (alıntıda `word_vectors` önceden yüklenmiş bir pretrained `KeyedVectors` nesnesidir)

Pretrained GloVe vektörlerini indirip kullanmak:

```python
>>> import gensim.downloader
>>> # Download the "glove-twitter-25" embeddings
>>> glove_vectors = gensim.downloader.load('glove-twitter-25')
>>>
>>> # Use the downloaded vectors as usual:
>>> glove_vectors.most_similar('twitter')
```

> Kaynak: [models.word2vec — Pretrained models (Gensim)](https://radimrehurek.com/gensim/models/word2vec.html) — gensim 4.4.0, "Pretrained models" (çıktı listesi kısaltıldı, uyarlanmıştır)

#### Embeddings as a window onto historical semantics

![Kelimelerin anlam kayması (1850s→1990s): gay, broadcast, awful](../../../NLP/fig/nlpB_semantic_change.png)

- Train embeddings separately on each decade of ~30 million books (Google Books, 1850–1990) and compare a word's neighbors over time (Hamilton, Leskovec & Jurafsky, 2016):
    - *gay*: *daft, cheerful, frolicsome* (1900s) → *bright, witty* (1950s) → *homosexual, lesbian* (1990s).
    - *broadcast*: *seed, sow, scatter* (1850s) → *newspapers, circulated* (1900s) → *radio, television, bbc* (1990s).
    - *awful*: *majestic, solemn, awe* (1850s) → *terrible, appalling* (1900s) → *weird, wonderful* (1990s).


#### Bias in embeddings

- Examples of analogies (Bolukbasi et al., 2016):
    - *Paris : France :: Tokyo : x* → x = *Japan* (correct and neutral).
    - *father : doctor :: mother : x* → x = *nurse* (biased).
    - *man : computer programmer :: woman : x* → x = *homemaker* (biased).
- **Implications:** algorithms that use embeddings — e.g., hiring searches for programmers — can reflect and propagate the biases in the training data, leading to discriminatory outcomes.
- Efforts to mitigate (debias) bias in embeddings are a critical area of ongoing research.

#### Historical embeddings as a tool to study cultural bias

- **Measuring bias:** compute a gender or ethnic bias for each adjective — e.g., how much closer the adjective (*smart*) is to "woman" synonyms than "man" synonyms, or to names of particular ethnicities (Garg et al., 2018).
- **Observed biases:**
    - **Competence adjectives** (*smart, wise, brilliant, resourceful, thoughtful, logical*) are biased toward men; this bias slowly decreases from 1960 to 1990.
    - **Dehumanizing adjectives** (*barbaric, monstrous, bizarre*) were biased toward Asians in the 1930s; this bias decreases over the 20th century.
- **Correlation with historical surveys:** these embedding-based findings match the results of old surveys done in the 1930s.
- Historical embeddings give a lens to examine cultural and societal biases over time — dildeki önyargılar, toplumun önyargılarını yansıtıyor.

### Sık yapılan hatalar / sınav tuzakları

- **Document frequency ≠ collection frequency.** idf'te $\text{df}_t$ = terimin geçtiği *doküman sayısı*; toplam geçiş sayısı değil (Romeo: cf = 113, df = 1).
- **Her dokümanda geçen kelimenin idf'i 0'dır**, dolayısıyla tf-idf'i de 0 (*good* örneği).
- tf için $1 + \log_{10}(\text{count})$ sadece count > 0 iken; count = 0 ise tf = 0 ($\log 0$ tanımsız).
- Dot product uzun (sık) vektörleri kayırır → benzerlik için **cosine** kullan. Negatif olmayan count vektörlerinde cosine 0–1 arasında.
- Word2Vec'te öğrenilen şey classifier'ın kendisi değil, **ağırlıklarıdır** (embedding). Eğitim sonrası classifier atılır.
- SGNS'te iki matris var ($W$ ve $C$); $k$ = her **pozitif örnek başına** negatif örnek sayısı.
- Küçük pencere → **syntactic** benzerlik; büyük pencere → **semantic/topical** benzerlik (ters hatırlanması sık yapılan hata).
- Static (Word2Vec, GloVe) vs contextual (ELMo, BERT): static'te her kelimenin tek vektörü vardır, polysemy (*bank*) ayrışmaz.

### Endüstride

- **TF-IDF** hâlâ arama (BM25'in akrabası), doküman benzerliği ve hızlı text classification baseline'ı olarak her yerde: `sklearn.feature_extraction.text.TfidfVectorizer`, Elasticsearch/OpenSearch skorlama.
- **Static embeddings** (gensim `Word2Vec`, `FastText`, pretrained GloVe) küçük veri, düşük kaynak, açıklanabilir benzerlik ve öneri sistemlerinde (item2vec, prod2vec) kullanılır.
- Modern sistemlerde kelime/cümle temsili için Transformer tabanlı **contextual** embedding'ler (BERT, sentence-transformers) standarttır; vektör veritabanlarında (FAISS, pgvector) benzerlik ölçüsü yine çoğunlukla **cosine**'dir.
- Embedding bias'ı ürünlerde (işe alım, arama sıralaması) gerçek risk; fairness testleri (WEAT vb.) ve debiasing yöntemleri uygulanır.

### Pratik

Dersin Tophat sorularından:

- **Soru:** Write one word that would be close to "Scrumptious" in vector space in Word2Vec embeddings.
    - **Cevap (örnek):** *delicious*, *tasty*, *yummy* — benzer bağlamlarda (yemek tarifleri, yorumlar) geçen kelimeler.
- **Soru:** What is one of the differences between "static" embeddings (e.g., Word2Vec) and "dynamic" embeddings (e.g., BERT)?
    - **Cevap:** Static embedding her kelimeye bağlamdan bağımsız tek bir vektör verir; dynamic/contextual embedding aynı kelimeye her cümlede bağlamına göre farklı bir vektör üretir (*river bank* vs *bank account*).
- **Soru:** cos(digital, information) ve cos(cherry, information)'u hesapla (tablo yukarıda).
    - **Cevap:** ≈ 0.996 ve ≈ 0.018.
- **Soru:** $N = 37$ oyunda *battle* 21 oyunda geçiyor; *Henry V*'te 13 kez geçiyorsa tf-idf nedir?
    - **Cevap:** $(1 + \log_{10} 13) \times \log_{10}(37/21) = 2.114 \times 0.246 \approx 0.520$.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 5 "Embeddings" ve Appendix J "PPMI". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/)
- Mikolov, T., Chen, K., Corrado, G., & Dean, J. (2013a). Efficient Estimation of Word Representations in Vector Space. [arXiv:1301.3781](https://arxiv.org/abs/1301.3781)
- Mikolov, T., Sutskever, I., Chen, K., Corrado, G. S., & Dean, J. (2013b). Distributed Representations of Words and Phrases and their Compositionality. NeurIPS 26. [arXiv:1310.4546](https://arxiv.org/abs/1310.4546)
- Pennington, J., Socher, R., & Manning, C. D. (2014). GloVe: Global Vectors for Word Representation. EMNLP. [ACL Anthology D14-1162](https://aclanthology.org/D14-1162/)
- Peters, M. et al. (2018). Deep contextualized word representations (ELMo). [arXiv:1802.05365](https://arxiv.org/abs/1802.05365)
- Hamilton, W. L., Leskovec, J., & Jurafsky, D. (2016). Diachronic Word Embeddings Reveal Statistical Laws of Semantic Change. ACL. [ACL Anthology P16-1141](https://aclanthology.org/P16-1141/)
- Bolukbasi, T., Chang, K.-W., Zou, J., Saligrama, V., & Kalai, A. (2016). Man is to Computer Programmer as Woman is to Homemaker? Debiasing Word Embeddings. NeurIPS. [arXiv:1607.06520](https://arxiv.org/abs/1607.06520)
- Garg, N., Schiebinger, L., Jurafsky, D., & Zou, J. (2018). Word embeddings quantify 100 years of gender and ethnic stereotypes. PNAS 115(16), E3635–E3644. [arXiv:1711.08412](https://arxiv.org/abs/1711.08412)
- Gensim 4.4.0 documentation: [models.word2vec](https://radimrehurek.com/gensim/models/word2vec.html), [models.keyedvectors](https://radimrehurek.com/gensim/models/keyedvectors.html)
- scikit-learn 1.10.0 documentation: [TfidfVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html), [Text feature extraction](https://scikit-learn.org/stable/modules/feature_extraction.html)
