---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 1 — Word Embeddings"
language: tr
source: LLM/01_word_embeddings.md
covers:
  - "Word embedding nedir, neden one-hot yerine dense vector kullanırız; word algebra (\"King − Man + Woman ≈ Queen\")"
  - "LSA ile Word2Vec farkı; Skip-gram ve CBOW mimarileri"
  - "Eğitimi hızlandıran/iyileştiren numaralar: frequent bigrams, subsampling, negative sampling"
  - "Gensim ile kendi embedding'ini eğitmek, `KeyedVectors`, pretrained modeller, t-SNE ile görselleştirme"
  - "GloVe ve fastText (karakter n-gram, OOV avantajı)"
  - "Araya Pratik 1 (cevap anahtarlı)"
sections:
  - {line: 40, title: "1.1 Word Embeddings nedir?"}
  - {line: 71, title: "1.2 LSA vs Word2Vec"}
  - {line: 94, title: "1.3 Skip-gram yaklaşımı"}
  - {line: 124, title: "1.4 CBOW yaklaşımı"}
  - {line: 141, title: "1.5 Eğitimi iyileştiren numaralar"}
  - {line: 183, title: "1.6 Gensim ile Word2Vec"}
  - {line: 281, title: "1.7 Görselleştirme: t-SNE"}
  - {line: 313, title: "1.8 GloVe ve fastText"}
  - {line: 349, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 358, title: "Endüstride"}
  - {line: 364, title: "Pratik"}
  - {line: 470, title: "Kaynaklar"}
---

## Ünite 1 — Word Embeddings

**Bu bölümde:**

- Word embedding nedir, neden one-hot yerine dense vector kullanırız; word algebra ("King − Man + Woman ≈ Queen")
- LSA ile Word2Vec farkı; Skip-gram ve CBOW mimarileri
- Eğitimi hızlandıran/iyileştiren numaralar: frequent bigrams, subsampling, negative sampling
- Gensim ile kendi embedding'ini eğitmek, `KeyedVectors`, pretrained modeller, t-SNE ile görselleştirme
- GloVe ve fastText (karakter n-gram, OOV avantajı)
- Araya Pratik 1 (cevap anahtarlı)

### 1.1 Word Embeddings nedir?

- **Word Embeddings**, numerical vector representations'dır; sayı bilgileri kelimelerin semantic ilişkisini ve anlamsal bilgilerini içerir.
- Bu **dense vectors** yapıları queries ve logical reasoning işlemlerini mümkün kılar.
- Bilgisayarın dili anlaması için kelimeleri "0" ve "1" gibi birbirinden kopuk etiketler (**one-hot encoding**) yerine bu dense vektörlerle temsil ederek onları çok boyutlu bir uzaya yerleştiririz; böylece benzer kelimeler geometrik olarak birbirine yakınsar.
- Mesela "She invented something to do with physics in Europe in the early 20th century." Bu kelimelerle birlikte Marie Curie'yi retrieve eder:

```python
answer_vector = wv['woman'] + wv['Europe'] + wv['physics'] + wv['20th century']
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (ders notundaki sözde-kod; `wv` eğitilmiş bir `KeyedVectors` nesnesidir, "20th century" gibi çok kelimeli ifadelerin sözlükte tek token olarak bulunması gerekir).

- Bu matematiksel işleme literatürde **word algebra** (vector arithmetic / analogy) denir; model kelimeleri öyle bir uzaya yerleştirir ki "Kral − Erkek + Kadın ≈ Kraliçe" gibi mantıksal sorgular sadece vektör toplama ve çıkarma işlemleriyle çözülebilir.

![King − man + woman ≈ queen: aynı ilişki ("female", "royal") uzayda aynı yönlü ok olur](../../../LLM/fig/p003_0.png)

- Word Vectors (`wv`) large corpus ve **unlabeled** datayı process ederek oluşturulur. Algoritmaya etiket vermene gerek yok; anlamları ve ilişkileri kendisi extract eder.
- Tek yapman gereken large enough bir corpus sağlamak.
- Bu, **unsupervised** (daha doğru adıyla self-supervised) nature'ın gücüdür.
- Her vektör hundreds of real numeric values olarak temsil edilir (tipik: 100–300 boyut).
- Hesaplama yaptığında tam bir word vector sonucuna ulaşamayabilirsin ama ona **en yakın** word vector muhtemel answer of your query olur.
- Bunu şöyle düşün: Vektör uzayı devasa bir deniz gibidir; yaptığın matematiksel işlemin sonucu boş bir koordinata düşse bile, o koordinata en yakın noktadaki kelimeyi seçmek (**nearest neighbor search**) en mantıklı cevabı verir.
- Word2Vec çok iyi bir **semantic** haritadır; geographic harita değildir. San Jose ile San Diego yakın mesela; yani linguistic olarak (benzer bağlamlarda geçenler) yakın olanlar yakın, coğrafi olarak değil.

Word algebra'nın orijinal paper'daki kanıtı: 1000 boyutlu Skip-gram vektörleri PCA ile 2 boyuta indirildiğinde her ülkeden başkentine giden ok yaklaşık **aynı yönde ve aynı uzunlukta**. Modele "başkent" kavramı hiç söylenmedi; ilişkiyi sadece bağlamlardan kendisi çıkardı. Türkiye → Ankara da aynı paralel oklardan biri.

![Ülke ve başkent vektörlerinin PCA ile 2 boyutlu izdüşümü: China → Beijing, Russia → Moscow, Turkey → Ankara, ... okları yaklaşık paralel.](../../../LLM/fig/paper_mikolov2013b_fig2.png)

> Figür: Mikolov et al. (2013b), *Distributed Representations of Words and Phrases and their Compositionality*, Figure 2 — [arXiv:1310.4546](https://arxiv.org/abs/1310.4546)

### 1.2 LSA vs Word2Vec

- **Latent Semantic Analysis (LSA)** ile de word vector oluşturabiliyoruz ama Word2Vec bize daha güçlü ve akıcı bir sonuç veriyor.

| | LSA | Word2Vec |
|---|---|---|
| "Birlikte geçme" tanımı | Aynı dökümanda olması yeterli | Aynı **window** içinde olmalı (ör. 5 kelime uzaklık) |
| Odak | Co-occurrence, genel döküman konusu (topic) | Yerel dizilim (**local context**), dilin daha derin incelikleri |
| İyi olduğu yer | Document classification, clustering | Semantic reasoning, analogy, kısa cümleler |
| Zayıf olduğu yer | Topic-word vector'leri akıcı değil; semantic reasoning'i yakalayamıyor, özellikle kısa cümlelerde | Hesaplaması pahalı, büyük corpus ister |

- Analogy (word algebra) sorularında Word2Vec, LSA'dan yaklaşık **4 kat** daha accurate sonuç verir (Mikolov et al., 2013 deneylerinde LSA ≈ %11, Word2Vec ≈ %45 civarı; rakam *Natural Language Processing in Action* kitabının aktardığı karşılaştırmadır).
- Bu vektörleri hesaplamak complex bir process'tir; computational power ve large data gereklidir.
- O yüzden genellikle **pretrained** olanlar kullanılır: Google (English Google News articles, 300 boyut), Stanford **GloVe**, Facebook **fastText** gibi.
- Bunu şöyle düşün: pretrained modeller, devasa veri merkezlerinde uzun süre eğitilmiş hazır "bilgi paketleri" gibidir; sıfırdan eğitmek yerine bu modelleri kullanarak projene büyük bir hız kazandırırsın.
- Word2Vec'i hesaplamak için iki yaklaşım vardır: **Skip-gram** ve **CBOW** (Mikolov et al., 2013a).

İki mimarinin orijinal çizimi birbirinin aynadaki görüntüsüdür: CBOW'da $w(t-2) \dots w(t+2)$ bağlam kelimeleri projection katmanında **toplanıp** ortadaki $w(t)$ tahmin edilir; Skip-gram'da tek bir $w(t)$'den çevresindeki dört kelime tahmin edilir. Aşağıdaki "Claude Monet" şekilleri bu şemanın somut bir cümleye uygulanmış hâlidir.

![Word2Vec mimarileri: CBOW (bağlam kelimeleri → SUM → merkez kelime w(t)) ve Skip-gram (merkez kelime w(t) → bağlam kelimeleri w(t−2)…w(t+2)).](../../../LLM/fig/paper_mikolov2013a_fig1.png)

> Figür: Mikolov et al. (2013a), *Efficient Estimation of Word Representations in Vector Space*, Figure 1 — [arXiv:1301.3781](https://arxiv.org/abs/1301.3781)

### 1.3 Skip-gram yaklaşımı

- Skip-gram, **input word'den context word'leri** (çevresindeki kelimeleri) tahmin eder.
- Örnek cümle: "Claude Monet painted the Grand Canal".
  - "painted" input olduğunda bir training pair'de "Claude" tahmin edilir; aradaki "Monet" **skip**'lenir (window = 2 ise "painted" için hedefler: Claude, Monet, the, Grand).
  - Aynı şekilde input "Monet" iken output'lar "Claude" ve "painted" olur (şekil).

![Skip-gram: one-hot "Monet" girişi, n hidden neuron, softmax çıkışı "Claude" / "painted"](../../../LLM/fig/p004_0.png)

- Mimari: 1 tane **M** nöronlu input layer, 1 tane **N** nöronlu hidden layer ve 1 tane **M** nöronlu output layer vardır.
  - $M$ = vocabulary size, $N$ = embedding dimension.
  - Hidden layer'da activation yoktur (linear); output layer'da **softmax** vardır.
- Skip-gram'ın felsefesi şudur: "Bana ortadaki kelimeyi ver, ben sana onun etrafındaki dünyayı tahmin edeyim." Bu yöntem özellikle nadir kelimeler (**rare terms**) üzerinde daha başarılı sonuçlar verir.
- Eğitim süreci bittiğinde output layer'ı çöpe atarız; sadece **input ile hidden layer arasındaki ağırlık matrisi** (weights) bizim kelime vektörlerimiz olur.
- Sınav notu: Hidden layer'daki nöron sayısı ($N$), her bir kelimenin kaç boyutlu bir vektörle (örn. 300 boyut) temsil edileceğini belirleyen temel parametredir.
- Input terimine ait one-hot vector ile hidden layer ağırlıkları arasındaki dot product, o kelimenin word vector embedding karşılığını verir.
- Bu işlem aslında bir matris çarpımıdır; ancak giriş vektörü sparse (tek bir 1) olduğu için bu çarpım, ağırlık matrisinden ilgili **satırı seçip çıkarmak (lookup table)** ile matematiksel olarak özdeştir:

$$
h = W^{\top} x_{\text{one-hot}} = W_{i,:} \qquad W \in \mathbb{R}^{M \times N}
$$

- Çıkıştaki softmax (center word $w_I$ verildiğinde context word $w_O$ olasılığı):

$$
P(w_O \mid w_I) = \frac{\exp\left({v'_{w_O}}^{\top} v_{w_I}\right)}{\sum_{w=1}^{M} \exp\left({v'_{w}}^{\top} v_{w_I}\right)}
$$

  - $v_w$: input (embedding) vektörü, $v'_w$: output vektörü, $M$: vocabulary size. Paydadaki toplam bütün sözlük üzerinden olduğu için pahalıdır; negative sampling bunu çözer (1.5).

### 1.4 CBOW yaklaşımı

- **CBOW (Continuous Bag of Words)** modelinde, merkezdeki kelime (**center word**) çevreleyen kelimelerden (**surrounding words**) tahmin edilir.
- Giriş olarak tüm çevreleyen terimlerin **multi-hot vector** hali verilir; bu, çevreleyen tüm token'ların one-hot vector'lerinin toplamıdır (sum of all one-hot vectors). (Orijinal implementasyonda context vektörlerinin ortalaması/toplamı hidden layer'a gider; fikir aynıdır.)
- CBOW mimarisinde çevreleyen kelimelerin **sırası önemsizdir**; hepsinin vektörleri toplanarak tek bir giriş oluşturulur, bu da modelin neden "kelime torbası" (bag of words) olarak adlandırıldığını açıklar.

![CBOW: multi-hot giriş (Claude, Monet, the, Grand = 1), softmax çıkışı "painted"](../../../LLM/fig/p005_0.png)

| | Skip-gram | CBOW |
|---|---|---|
| Yön | center word → context words | context words → center word |
| Küçük corpus | Daha iyi; aynı cümleden daha fazla training pair çıkar | Daha az örnek |
| Rare terms | Daha başarılı | Zayıf |
| Frequent terms | — | Daha yüksek accuracy |
| Eğitim hızı | Daha yavaş | Daha hızlı (faster for training) |
| Gensim parametresi | `sg=1` | `sg=0` (default) |

### 1.5 Eğitimi iyileştiren numaralar

Üçü de Mikolov et al. (2013b) makalesinden gelir.

#### Frequent bigrams / trigrams

- Örneğin "San" genellikle "Francisco" tarafından takip edilir; Word2Vec'in doğruluğunu artırmak için **co-occurrence frequencies** kullanılarak bigram ve trigram token'ları oluşturulur.
- Skor formülü:

$$
\text{score}(w_i, w_j) = \frac{\text{count}(w_i w_j) - \delta}{\text{count}(w_i) \times \text{count}(w_j)}
$$

  - $\delta$: discounting coefficient; çok nadir kelimelerden oluşan sahte bigram'ları engeller.
- Hesaplanan skor belirlenen **threshold** değerinden yüksekse, "San_Francisco" gibi tek bir bigram token'ı oluşturulur. Trigram için aynı işlem bigram'lanmış corpus üzerinde bir kez daha çalıştırılır.

#### Subsampling of frequent words

- "the" ve "to" gibi kelimelerin çok fazla anlam taşımadığı kabul edilir; "the" gibi bir kelimenin diğerleriyle yan yana gelmesi **less meaningful connections** kurulmasına neden olur.
- Her kelime $w_i$ eğitimde şu olasılıkla **atılır** (discard):

$$
P(w_i) = 1 - \sqrt{\frac{t}{f(w_i)}}
$$

  - $f(w_i)$: kelimenin tüm corpus üzerindeki (göreli) sıklığı.
  - $t$: frequency threshold; makalede tipik değer $10^{-5}$ civarıdır (ders notunda $10^{-5}$ ile $10^{-6}$ arası). $f(w_i) \le t$ olan kelimeler hiç atılmaz.

#### Negative sampling

- Sorun: bir neural network içinde backpropagation sırasında **her** ağırlığın güncellenmesi çok maliyetlidir (softmax paydası tüm sözlüğü dolaşır).
- Çözüm: her training pair için rastgele $k$ tane (ör. 5) **negative word** seçilir; sadece pozitif kelimenin ve bu negatiflerin output ağırlıkları güncellenir.
- Böylece tüm sözlük boyutundaki devasa ağırlık matrisini güncellemek yerine, sadece 1 pozitif + 5 negatif örnek üzerinden işlem yaparak hesaplama maliyetini dramatik şekilde düşürürsün.
- Objective (bir pozitif çift için maksimize edilir):

$$
\log \sigma\left({v'_{w_O}}^{\top} v_{w_I}\right) + \sum_{i=1}^{k} \mathbb{E}_{w_i \sim P_n(w)} \left[ \log \sigma\left(-{v'_{w_i}}^{\top} v_{w_I}\right) \right]
$$

  - $\sigma$: sigmoid; $P_n(w)$: noise distribution, makalede unigram dağılımının $3/4$ üssü ($U(w)^{3/4}$).
  - Makaledeki öneri: küçük veri setlerinde $k = 5$–$20$, büyük veri setlerinde $k = 2$–$5$.

### 1.6 Gensim ile Word2Vec

- **Gensim** kütüphanesi kullanılarak kendi embedding'ini oluşturabilirsin; bunun için veriyi tokenize edip `Word2Vec` sınıfına uygun parametrelerle (örn. `vector_size`, `window`) vermen yeterlidir.

Ders notundaki kod (slayttan; tek blok hâlinde birleştirildi):

```python
from gensim.models import Word2Vec, KeyedVectors

model = Word2Vec(sentences=data, vector_size=100, window=5)

model.wv.most_similar("man")

vec = model.wv["king"] - model.wv["man"] + model.wv["woman"]
model.wv.most_similar(vec)

model.wv.most_similar(positive=["king", "woman"], negative=["man"])

model.save("word2vec.model")
```

> Not: bu örnek dokümantasyondan değil, ders notundaki slayt kodudur. `data`, token listelerinden oluşan bir liste olmalıdır (ör. `[["king", "queen"], ...]`). Güncel Gensim (4.x) sürümünde ham bir vektöre en yakın kelimeler için `model.wv.similar_by_vector(vec)` çağrısı daha güvenlidir.

Resmî dokümandaki karşılığı:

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

> Kaynak: [models.word2vec – Word2vec embeddings](https://radimrehurek.com/gensim/models/word2vec.html) — gensim, [`gensim/models/word2vec.py#L33-L68`](https://github.com/piskvorky/gensim/blob/37f90ec121eb7cd401448a947e80953e0c53ccdc/gensim/models/word2vec.py#L33-L68)

- Eğitilmiş vektörlerin **`KeyedVectors`** olarak ayrılmasının sebebi şudur: Eğer full model state bilgisine (eğitime devam etmek için gereken hidden weights, vocabulary frequencies vb.) ihtiyacın yoksa, sadece vektörleri ve anahtarlarını (keys) tutmak bellek yönetimi açısından daha verimlidir.

```python
>>> from gensim.models import KeyedVectors
>>>
>>> # Store just the words + their trained embeddings.
>>> word_vectors = model.wv
>>> word_vectors.save("word2vec.wordvectors")
>>>
>>> # Load back with memory-mapping = read-only, shared across processes.
>>> wv = KeyedVectors.load("word2vec.wordvectors", mmap='r')
>>>
>>> vector = wv['computer']  # Get numpy vector of a word
```

> Kaynak: [models.word2vec – Word2vec embeddings](https://radimrehurek.com/gensim/models/word2vec.html) — gensim, [`gensim/models/word2vec.py#L79-L88`](https://github.com/piskvorky/gensim/blob/37f90ec121eb7cd401448a947e80953e0c53ccdc/gensim/models/word2vec.py#L79-L88)

- Bigram/trigram'ları Gensim'de `Phrases` ile çıkarırsın (1.5'teki skor formülünün implementasyonu):

```python
>>> from gensim.models import Phrases
>>>
>>> # Train a bigram detector.
>>> bigram_transformer = Phrases(common_texts)
>>>
>>> # Apply the trained MWE detector to a corpus, using the result to train a Word2vec model.
>>> model = Word2Vec(bigram_transformer[common_texts], min_count=1)
```

> Kaynak: [models.word2vec – Word2vec embeddings](https://radimrehurek.com/gensim/models/word2vec.html) — gensim, [`gensim/models/word2vec.py#L130-L136`](https://github.com/piskvorky/gensim/blob/37f90ec121eb7cd401448a947e80953e0c53ccdc/gensim/models/word2vec.py#L130-L136)

- **Pretrained** kelime vektörü modelleri kullanılabilir; örneğin `limit` parametresi ile en sık geçen 200 bin kelime yüklenebilir:

```python
from gensim.models import KeyedVectors

# GoogleNews vektörleri sıklığa göre sıralıdır; limit=200000 ilk 200 bin kelimeyi yükler
wv = KeyedVectors.load_word2vec_format(
    "GoogleNews-vectors-negative300.bin.gz", binary=True, limit=200000
)
print(wv.most_similar(positive=["king", "woman"], negative=["man"], topn=1))
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (`load_word2vec_format` ve `limit` parametresi Gensim `KeyedVectors` API'sindedir; dosya adı Google'ın yayımladığı arşivin adıdır).

- Dosya indirmeden, `gensim.downloader` ile de yüklenebilir:

```python
>>> import gensim.downloader
>>> # Download the "glove-twitter-25" embeddings
>>> glove_vectors = gensim.downloader.load('glove-twitter-25')
>>>
>>> # Use the downloaded vectors as usual:
>>> glove_vectors.most_similar('twitter')
```

> Kaynak: [models.word2vec – Word2vec embeddings](https://radimrehurek.com/gensim/models/word2vec.html) — gensim, [`gensim/models/word2vec.py#L146-L167`](https://github.com/piskvorky/gensim/blob/37f90ec121eb7cd401448a947e80953e0c53ccdc/gensim/models/word2vec.py#L146-L167) (çıktı satırları kısaltıldı)

### 1.7 Görselleştirme: t-SNE

- Kelime vektörlerini görüntülemek (displaying) için **t-SNE (t-Distributed Stochastic Neighbor Embedding)** tekniği kullanılarak veriler görselleştirilebilir.
- t-SNE, çok boyutlu vektörleri 2 veya 3 boyuta indirgerken benzer kelimelerin birbirine yakın kalmasını sağlayan, **doğrusal olmayan** bir dimensionality reduction tekniğidir.
- Derste şehir isimleri üzerinden denendi (bigram'lar `_` ile birleşik token):

```python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.manifold import TSNE

cities = ["Los_Angeles", "New_York", "Boston", "Berlin",
          "Frankfurt", "Ankara", "Istanbul", "Seattle", "Houston",
          "San_Diego", "Paris", "Nice", "Milano", "Rome", "Athens",
          "Copenhagen", "London", "Munich", "Bonn", "Barcelona",
          "Budapest", "Prague", "Vienna", "Amsterdam", "Eindhoven",
          "Utrecht", "Rotterdam", "Manchester", "Venice", "Izmir",
          "Antalya", "Moscow", "Bruges", "Dublin", "Ghent",
          "San_Francisco", "Cologne"]

X = np.array([wv[c] for c in cities])            # (37, 300)
X_2d = TSNE(n_components=2, perplexity=5, random_state=0).fit_transform(X)

plt.figure(figsize=(8, 6))
plt.scatter(X_2d[:, 0], X_2d[:, 1])
for (x, y), name in zip(X_2d, cities):
    plt.annotate(name, (x, y))
plt.show()
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (şehir listesi ders notundan; `wv` yukarıda yüklenen Google News `KeyedVectors`; `perplexity` örnek sayısından küçük olmalıdır).

### 1.8 GloVe ve fastText

- **GloVe (Global Vectors)**, Stanford tarafından geliştirilen diğer pretrained modeldir (Pennington et al., 2014). Local window üzerinden tek tek tahmin yapmak yerine, **global co-occurrence matrix** üzerinde doğrudan bir optimizasyon yapar: kelime vektörlerinin dot product'ı, birlikte geçme sayısının logaritmasına yaklaşacak şekilde **weighted least squares** ile eğitilir. Bu yönüyle SVD'ye (matrix factorization) benzer; ama SVD'nin kendisi değildir ve yine gradient tabanlı (AdaGrad) eğitilir.

$$
J = \sum_{i,j=1}^{V} f(X_{ij}) \left( w_i^{\top} \tilde{w}_j + b_i + \tilde{b}_j - \log X_{ij} \right)^2
$$

  - $X_{ij}$: $i$ ve $j$ kelimelerinin birlikte geçme sayısı, $f$: çok sık çiftleri bastıran ağırlık fonksiyonu.
  - GloVe'un çıkış noktası, anlamın ham olasılıklarda değil **olasılık oranlarında** saklandığı gözlemidir. Paper'ın Table 1'i (6 milyar token'lık corpus):

| | $k$ = solid | $k$ = gas | $k$ = water | $k$ = fashion |
|---|---|---|---|---|
| $P(k \mid \text{ice})$ | $1.9 \times 10^{-4}$ | $6.6 \times 10^{-5}$ | $3.0 \times 10^{-3}$ | $1.7 \times 10^{-5}$ |
| $P(k \mid \text{steam})$ | $2.2 \times 10^{-5}$ | $7.8 \times 10^{-4}$ | $2.2 \times 10^{-3}$ | $1.8 \times 10^{-5}$ |
| $P(k \mid \text{ice}) / P(k \mid \text{steam})$ | $8.9$ | $8.5 \times 10^{-2}$ | $1.36$ | $0.96$ |

> Tablo: Pennington et al. (2014), *GloVe: Global Vectors for Word Representation*, Table 1 — [ACL Anthology D14-1162](https://aclanthology.org/D14-1162/)

  - Oran "ice"a özgü bağlamda (solid) 1'den çok büyük, "steam"e özgü bağlamda (gas) 1'den çok küçük; ikisiyle de ilgili (water) ya da ilgisiz (fashion) kelimelerde ≈ 1. Kayıp fonksiyonundaki $\log X_{ij}$ terimi bu oranları vektör farklarına taşımanın yoludur.
  - Ağırlık fonksiyonu $f$ ise şöyle: $f(x) = (x / x_{\max})^{\alpha}$ ($x < x_{\max}$ iken), aksi hâlde 1; paper $\alpha = 3/4$ kullanır. Nadir çiftlerin gürültüsü bastırılır, çok sık çiftlerin ağırlığı da 1'de kesilir.

![GloVe ağırlık fonksiyonu f(X_ij), α = 3/4: x_max'a kadar artıyor, sonra 1'de sabit.](../../../LLM/fig/paper_pennington2014_fig1.png)

> Figür: Pennington et al. (2014), *GloVe: Global Vectors for Word Representation*, Figure 1 — [ACL Anthology D14-1162](https://aclanthology.org/D14-1162/)

- **fastText** (Bojanowski et al., 2017) kelimeyi tek parça görmez; her kelimeyi **karakter n-gram'larının** toplamı olarak temsil eder ve Skip-gram hedefini bu alt parçalar üzerinden eğitir.
- Örneğin "whisper" kelimesi 2 ve 3 karakterli gram'lara parçalanırsa: "wh, whi, hi, his, is, isp, sp, spe, pe, per, er". (Orijinal fastText varsayılanı 3–6 karakterli n-gram'lardır ve kelime sınırları `<` `>` ile işaretlenir: `<wh, whi, his, ..., er>`.)
- fastText'in bu karakter seviyesindeki yaklaşımı, modelin sözlük dışı (**out-of-vocabulary, OOV**) kelimelerle karşılaştığında bile o kelimenin alt parçalarından yola çıkarak anlamlı bir vektör üretebilmesini sağlar. Türkçe gibi eklemeli dillerde bu çok işe yarar.

| | Word2Vec | GloVe | fastText |
|---|---|---|---|
| Eğitim sinyali | Local context window (predictive) | Global co-occurrence counts | Local context + karakter n-gram |
| Birim | Kelime | Kelime | Kelime + subword |
| OOV kelime | Vektör yok | Vektör yok | n-gram'lardan vektör üretir |

### Sık yapılan hatalar / sınav tuzakları

- Skip-gram ve CBOW yönünü karıştırmak: Skip-gram **merkez → bağlam**, CBOW **bağlam → merkez**.
- Final embedding olarak output ağırlıklarını (`model.syn1neg`) kullanmak: embedding **input–hidden** ağırlık matrisidir (`model.wv`).
- Hidden layer'da activation olduğunu sanmak: yoktur, lookup + linear projection'dır.
- Negative sampling'in "negatif örnekleri veri setinden çıkarmak" olduğunu sanmak: softmax'ı $k+1$ binary sınıflandırmaya çevirir, pozitif kelimenin ağırlıkları yine güncellenir.
- Word2Vec/GloVe embedding'leri **static**'tir: "bank" kelimesinin nehir kıyısı ve finans anlamı aynı vektördür. Bağlama göre değişen (contextual) temsil BERT ile gelir (Ünite 2).
- t-SNE çıktısındaki eksen değerlerinin ve kümeler arası mesafelerin anlamı yoktur; sadece yerel komşuluk korunur.

### Endüstride

- Bugün static word embedding'ler çoğu yerde yerini contextual / sentence embedding modellerine (Sentence-Transformers, API tabanlı embedding modelleri) bıraktı; ama hafif sınıflandırma, anahtar kelime genişletme, öneri sistemlerinde "item2vec" gibi kullanımlarda Word2Vec/fastText hâlâ ucuz ve hızlı bir baseline'dır.
- Türkçe için fastText'in 157 dil için yayımladığı pretrained vektörler OOV dayanıklılığı nedeniyle sık tercih edilir.
- Nearest neighbor search büyük ölçekte FAISS, ScaNN, HNSW tabanlı vector database'lerle yapılır (Ünite 7).

### Pratik

#### Araya Pratik 1: Word Embeddings

**01-A — Kısa Hatırlatma**

- Skip-gram: merkez kelime → bağlam kelimeleri; CBOW: bağlam → merkez kelime.
- Eğitim bitince output layer değil, input–hidden ağırlık matrisi embedding olarak kullanılır.
- fastText OOV kelimelerde karakter n-gram sayesinde Word2Vec/GloVe'dan avantajlıdır.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | Corpus tokenlara ayrılır | [U01-P1: ______] |
| 2 | Vocabulary ve window çiftleri kurulur | [U01-P2: ______] |
| 3 | Skip-gram veya CBOW seçilir | [U01-P3: ______] |
| 4 | Negative sampling maliyeti düşürür | [U01-P4: ______] |
| 5 | Embedding matrisi alınır | [U01-P5: ______] |

Cevap Anahtarı: P1=tokens; P2=window / training pairs; P3=sg=1 / sg=0; P4=negative sampling; P5=input-hidden weights

**01-B — Kritik Kodlar (Boşluklu)**

```python
from gensim.models import [U01-01: ____________]

sentences = [
    ['marie', 'curie', 'physics', 'europe'],
    ['king', 'queen', 'man', 'woman'],
    ['paris', 'france', 'ankara', 'turkey'],
]
model = [U01-01: ____________](
    sentences,
    vector_size=[U01-02: ____________],
    window=[U01-03: ____________],
    min_count=1,
    workers=1,
    sg=[U01-04: ____________],
    negative=[U01-05: ____________]
)
wv = model.[U01-06: ____________]
query = wv.most_similar(
    positive=['king', 'woman'],
    negative=['man'],
    topn=[U01-07: ____________]
)
print(query[0][0])
```

Cevap Anahtarı: U01-01=Word2Vec; U01-02=100/300; U01-03=5; U01-04=1; U01-05=5; U01-06=wv; U01-07=1

**01-C — Output / Davranış Tahmini**

```python
scores = {'kedi-kopek': 0.73, 'kedi-araba': 0.12, 'king-queen': 0.71}
print(max(scores, key=scores.get))
print(round(scores['kedi-kopek'] - scores['kedi-araba'], 2))
```

Cevap Anahtarı: `kedi-kopek`; `0.61`

**Kod Hatası ve Nedeni**

```python
# Hata nerede?
embedding_matrix = model.syn1neg
# Bu matris final word vector olarak kullanılıyor.
```

Cevap Anahtarı: Skip-gram/Word2Vec'te final embedding için genelde input-hidden ağırlıkları / `model.wv` kullanılır; negative sampling output ağırlığını (`syn1neg`) doğrudan final temsil sanmak tuzaktır.

**01-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | Word Embeddings konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | Skip-gram: merkez kelime → bağlam kelimeleri; CBOW: bağlam → merkez kelime. | | |
| 3 | Word Embeddings için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | Word Embeddings sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. Word Embeddings ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**01-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | ________: merkez kelime → bağlam kelimeleri; CBOW: bağlam → merkez kelime. |
| 2 | Eğitim bitince output layer değil, input-hidden ağırlık matrisi embedding olarak kullanılır ________. |
| 3 | fastText OOV kelimelerde karakter n-gram sayesinde Word2Vec/GloVe'dan avantajlıdır ________. |
| 4 | Word Embeddings pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) Skip-gram; 2) kritik ifade; 3) kritik ifade; 4) sg=1 / sg=0

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Mikolov, T., Chen, K., Corrado, G., & Dean, J. (2013a). *Efficient Estimation of Word Representations in Vector Space.* [arXiv:1301.3781](https://arxiv.org/abs/1301.3781)
- Mikolov, T., Sutskever, I., Chen, K., Corrado, G., & Dean, J. (2013b). *Distributed Representations of Words and Phrases and their Compositionality.* NeurIPS. [arXiv:1310.4546](https://arxiv.org/abs/1310.4546)
- Pennington, J., Socher, R., & Manning, C. D. (2014). *GloVe: Global Vectors for Word Representation.* EMNLP. [ACL Anthology D14-1162](https://aclanthology.org/D14-1162/)
- Bojanowski, P., Grave, E., Joulin, A., & Mikolov, T. (2017). *Enriching Word Vectors with Subword Information.* TACL. [arXiv:1607.04606](https://arxiv.org/abs/1607.04606)
- van der Maaten, L., & Hinton, G. (2008). *Visualizing Data using t-SNE.* JMLR 9. [jmlr.org](https://www.jmlr.org/papers/v9/vandermaaten08a.html)
- Lane, H., Howard, C., & Hapke, H. (2019). *Natural Language Processing in Action*, Bölüm 6 (word vectors). Manning. (Dersin Word2Vec anlatımının ve "Claude Monet" şekillerinin kaynağı; açık erişim değil.)
- Řehůřek, R. *Gensim: models.word2vec* dokümantasyonu. [radimrehurek.com/gensim](https://radimrehurek.com/gensim/models/word2vec.html)
