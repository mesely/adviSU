---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 7 — Semantic Search, Cross-Encoder ve Retrieval-Augmented Generation (RAG)"
language: tr
source: LLM/07_semantic_search_rag.md
covers:
  - "Lexical (BM25) vs semantic search; neden embedding'e ihtiyacımız var"
  - "Dense retrieval: bi-encoder'ın 5 adımı, mean vs CLS pooling, cosine vs dot product, bi-encoder'ın limitleri"
  - "Reranking: cross-encoder; bi-encoder ve cross-encoder'ın eğitimi (MultipleNegativesRankingLoss, BCE, hard negatives)"
  - "Two-stage pipeline ve chunking stratejileri"
  - "RAG ve advanced RAG patterns (query rewriting, multi-query, multi-hop, hybrid, HyDE)"
  - "Retrieval metrikleri (Hit@k, Precision@k, MAP, nDCG, MRR) ve RAG değerlendirmesi; Araya Pratik 6"
sections:
  - {line: 42, title: "7.1 Why Semantic Search?"}
  - {line: 62, title: "7.2 Dense Retrieval — Bi-Encoders"}
  - {line: 207, title: "7.3 Reranking — Cross-Encoders"}
  - {line: 285, title: "7.4 Training Bi-Encoders and Cross-Encoders"}
  - {line: 352, title: "7.5 Two-Stage Pipeline"}
  - {line: 360, title: "7.6 Chunking Long Texts"}
  - {line: 390, title: "7.7 Retrieval-Augmented Generation (RAG)"}
  - {line: 430, title: "7.8 Advanced RAG Patterns"}
  - {line: 456, title: "7.9 Evaluation Metrics (Retrieval)"}
  - {line: 527, title: "7.10 RAG Evaluations"}
  - {line: 538, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 548, title: "Endüstride"}
  - {line: 555, title: "Pratik"}
  - {line: 649, title: "Kaynaklar"}
---

## Ünite 7 — Semantic Search, Cross-Encoder ve Retrieval-Augmented Generation (RAG)

**Bu bölümde:**

- Lexical (BM25) vs semantic search; neden embedding'e ihtiyacımız var
- Dense retrieval: bi-encoder'ın 5 adımı, mean vs CLS pooling, cosine vs dot product, bi-encoder'ın limitleri
- Reranking: cross-encoder; bi-encoder ve cross-encoder'ın eğitimi (MultipleNegativesRankingLoss, BCE, hard negatives)
- Two-stage pipeline ve chunking stratejileri
- RAG ve advanced RAG patterns (query rewriting, multi-query, multi-hop, hybrid, HyDE)
- Retrieval metrikleri (Hit@k, Precision@k, MAP, nDCG, MRR) ve RAG değerlendirmesi; Araya Pratik 6

### 7.1 Why Semantic Search?

- Klasik arama algoritmaları (ör. SQL'deki `LIKE` sorguları) **exact word** mantığıyla çalışır; buna **lexical** veya **keyword search** denir.
- En popüler algoritma **BM25**'tir; **TF-IDF**'in bir iyileştirmesidir (term frequency doygunluğu ve doküman uzunluğu normalizasyonu ekler).
- Sorun: Query ile dokümanda **aynı sözcükler yoksa** BM25 o dokümanı kaçırabilir ("car" arayan "automobile" geçen dokümanı bulamaz).
- **Semantic search** kelimeleri değil, **anlamları** eşleştirir. Anlamca yakın olan sonuçlar bulunur; daha precise ve accurate sonuç verir.
- Buna ulaşmak için anlamları sürekli bir uzayda vektör olarak (**embedding**) tutmamız gerekir.
- Language model'leri arama için kullanan, tipik olarak bir pipeline içinde birleştirilen **3 temel yaklaşım** vardır:
  1. **Dense retrieval** (bi-encoder): query ve dokümanları embedding'e çevirip en yakın komşuyu bulmak.
  2. **Reranking** (cross-encoder): bulunan adayları query ile birlikte okuyup yeniden sıralamak.
  3. **Retrieval-Augmented Generation (RAG)**: bulunan dokümanları LLM'e verip cevap ürettirmek.

BM25'in skor formülü (Robertson & Zaragoza, 2009):

$$
\text{BM25}(q, d) = \sum_{t \in q} \text{IDF}(t) \cdot \frac{f(t, d)\,(k_1 + 1)}{f(t, d) + k_1 \left(1 - b + b \frac{|d|}{\text{avgdl}}\right)}
$$

- $f(t, d)$: $t$ teriminin $d$'deki frekansı; $|d|$: doküman uzunluğu; avgdl: ortalama doküman uzunluğu; $k_1 \approx 1.2\text{–}2.0$ (TF doygunluğu), $b \approx 0.75$ (uzunluk normalizasyonu).

### 7.2 Dense Retrieval — Bi-Encoders

- **Bi-encoder** bir neural network'tür: metni vektöre çevirir. Sonra tüm iş bir **nearest neighbour search**'e döner.
- Bi-encoder'ın kalbinde **BERT** veya **RoBERTa** gibi pre-trained bir transformer vardır.

Bi-encoder'ın forward pass'i:

1. **Tokenization:** Input text subword token'lara bölünür, `[CLS]` ve `[SEP]` eklenir.
2. **Embedding lookup:** Her token, öğrenilmiş embedding tablosundan başlangıç vektörünü alır (Word2Vec'in trainable hâli gibi düşün).
3. **Transformer layers:** Token'lar birden çok self-attention + FFN katmanından geçer. Bundan sonra her token'ın, kendi kimliğini **ve** diğer token'larla ilişkilerini ifade eden bir **contextual vector**'ü olur.
4. **Pooling:** Elimizde her token için bir vektör var (ör. 512 token × 768 boyut). Bunlar tüm cümleyi temsil eden **tek bir vektöre** indirilir; en yaygın yaklaşım **mean pooling**'dir.
5. **Optional normalization:** Vektör **L2 normalize** edilir; böylece tüm vektörler birim hiperküre (**hypersphere**) üzerinde yer alır ve cosine similarity ile dot product **eşitlenir**.

![Bi-encoder forward pass: query ve doküman aynı encoder'dan ayrı ayrı geçiyor, mean pooling ile 768 boyutlu vektörler çıkıyor; cos(q, d) = 0.89. Doküman tarafı offline hesaplanabilir; hiçbir encoder diğerinin metnini görmez.](../../../LLM/fig/p056_0.png)

Bu forward pass'in yayımlanmış ilk hâli Sentence-BERT'tir: iki cümle **aynı ağırlıkları paylaşan** (siamese) iki BERT'ten ayrı ayrı geçer, pooling ile $u$ ve $v$ vektörlerine iner ve inference'ta skor sadece $\cos(u, v) \in [-1, 1]$'dir. İki metin hiçbir zaman birlikte encode edilmediği için doküman vektörleri önceden hesaplanıp index'lenebilir.

![SBERT inference mimarisi: Sentence A ve Sentence B ayrı ayrı BERT → pooling → u, v; skor cosine-sim(u, v).](../../../LLM/fig/paper_reimers2019_fig2.png)

> Figür: Reimers & Gurevych (2019), *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*, Figure 2 — [arXiv:1908.10084](https://arxiv.org/abs/1908.10084)


#### Mean Pooling vs CLS Pooling: kritik tasarım kararı

Encoder'ın sonunda **her token için** bir hidden state vektörü var; bizim ise **her cümle için** tek bir vektöre ihtiyacımız var:

| Approach | Nasıl çalışır? | Güçlü yan | Zayıf yan |
|---|---|---|---|
| **[CLS] Token** | Sadece `[CLS]`'ın hidden state'i alınır; BERT bu token tüm diziye attend edecek şekilde tasarlandı | Basit; BERT'in sınıflandırma için pre-train edildiği şey | Fine-tuning olmadan semantic similarity'de iyi çalışmaz; cümle anlamını iyi yakalamayabilir |
| **Mean Pooling** | TÜM token'ların hidden state'lerinin ortalaması (padding hariç); her token eşit katkı | Cümlenin daha fazlasını yakalar; sentence embedding'de genellikle `[CLS]`'tan iyi; SentenceTransformers'ta varsayılan | Stop word'ler (the, a, is) sinyali sulandırabilir; weighted pooling ile hafifletilir |
| **Max Pooling** | Her boyut için tüm pozisyonlardaki maksimum değer | En belirgin feature'ları öne çıkarır | Retrieval'da pratikte nadiren kullanılır |

Mean pooling'in formülü ($m_i \in \{0, 1\}$ attention mask):

$$
\mathbf{s} = \frac{\sum_{i=1}^{n} m_i\, \mathbf{h}_i}{\sum_{i=1}^{n} m_i}
$$

`all-MiniLM-L6-v2` model kartındaki "sentence-transformers olmadan" kullanım tam olarak bunu yapar (mask'li ortalama + L2 normalize):

```python
from transformers import AutoTokenizer, AutoModel
import torch
import torch.nn.functional as F

#Mean Pooling - Take attention mask into account for correct averaging
def mean_pooling(model_output, attention_mask):
    token_embeddings = model_output[0] #First element of model_output contains all token embeddings
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(
        input_mask_expanded.sum(1), min=1e-9)


# Sentences we want sentence embeddings for
sentences = ['This is an example sentence', 'Each sentence is converted']

# Load model from HuggingFace Hub
tokenizer = AutoTokenizer.from_pretrained('sentence-transformers/all-MiniLM-L6-v2')
model = AutoModel.from_pretrained('sentence-transformers/all-MiniLM-L6-v2')

# Tokenize sentences
encoded_input = tokenizer(sentences, padding=True, truncation=True, return_tensors='pt')

# Compute token embeddings
with torch.no_grad():
    model_output = model(**encoded_input)

# Perform pooling
sentence_embeddings = mean_pooling(model_output, encoded_input['attention_mask'])

# Normalize embeddings
sentence_embeddings = F.normalize(sentence_embeddings, p=2, dim=1)
```

> Kaynak: [sentence-transformers/all-MiniLM-L6-v2 — model card, "Usage (HuggingFace Transformers)"](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) — Hugging Face Hub, `README.md` (uyarlanmıştır: 100 karakter sınırı için `return` satırı bölündü, son `print` satırları çıkarıldı)

#### Similarity function

İki embedding vektörümüz $\mathbf{u}, \mathbf{v}$ olduğunda:

$$
\text{cosine}(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\lVert \mathbf{u} \rVert\, \lVert \mathbf{v} \rVert}
\qquad\qquad
\text{dot}(\mathbf{u}, \mathbf{v}) = \mathbf{u} \cdot \mathbf{v} = \sum_{i} u_i v_i
$$

- **Cosine similarity** semantic search için standarttır (vektör uzunluğundan bağımsız, sadece yön).
- **Dot product** daha hızlıdır; **FAISS** gibi vektör arama kütüphanelerinde kullanılır. Vektörler L2-normalize edilmişse ikisi aynı sonucu verir.

Hugging Face `sentence-transformers` ile semantic search (query ve dokümanlar ayrı encode ediliyor):

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("Qwen/Qwen3-Embedding-0.6B")

query = "Which planet is known as the Red Planet?"
documents = [
    "Jupiter is the largest planet in our solar system.",
    "Mars gets its reddish color from iron minerals in its soil.",
    "Photosynthesis lets plants turn sunlight into energy.",
]

query_embedding = model.encode_query(query)
document_embeddings = model.encode_document(documents)
print(query_embedding.shape, document_embeddings.shape)
# (1024,) (3, 1024)

scores = model.similarity(query_embedding, document_embeddings)[0]
for index in scores.argsort(descending=True):
    print(f"{scores[index]:.4f}: {documents[index]}")
# 0.6115: Mars gets its reddish color from iron minerals in its soil.
# 0.4360: Jupiter is the largest planet in our solar system.
# 0.1893: Photosynthesis lets plants turn sunlight into energy.
```

> Kaynak: [Quickstart — Sentence Transformers documentation](https://sbert.net/docs/quickstart.html) — UKPLab/sentence-transformers `master`, [docs/quickstart.rst](https://github.com/UKPLab/sentence-transformers/blob/master/docs/quickstart.rst)

Milyonlarca doküman için en yakın komşu araması bir vektör index'i ile yapılır. FAISS'in resmî tutorial'ındaki en basit (exact, brute-force) index:

```python
import faiss  # make faiss available

index = faiss.IndexFlatL2(d)  # build the index
print(index.is_trained)
index.add(xb)  # add vectors to the index
print(index.ntotal)

k = 4  # we want to see 4 nearest neighbors
D, I = index.search(xb[:5], k)  # sanity check
print(I)
print(D)
D, I = index.search(xq, k)  # actual search
```

> Kaynak: [facebookresearch/faiss — tutorial/python/1-Flat.py](https://github.com/facebookresearch/faiss/blob/95ed98f7686f2c9cc89e92fe573e969ce21f3d4f/tutorial/python/1-Flat.py) — FAISS `main` (uyarlanmıştır: rastgele `xb`, `xq` üretim satırları çıkarıldı). Normalize edilmiş embedding'lerde cosine için `faiss.IndexFlatIP` (inner product) kullanılır; ölçek büyüyünce IVF/HNSW gibi **ANN** index'lerine geçilir.

#### Bi-encoder'ın limitleri

- **Compression bottleneck (representation bottleneck):** Her anlam tek bir vektöre sığmak zorunda. Uzun dokümanlarda önemli detaylar ortalamada kaybolur (**averaged away**).
- **Query-document interaction yok:** Encoding aşamasında query ile doküman birbirini görmez; bu yüzden **negation**'ları ("X olmayan...") iyi modelleyemez.
- **Query-document asymmetry:** "When was X released?" sorusu ile "X was released in 2014" cümlesi biçim olarak çok farklıdır; eşleşebilmeleri için model bu tür çiftlerle **açıkça eğitilmelidir**.
- **Out-of-domain degradation:** Model Wikipedia gibi genel metinlerle eğitildiyse hukuk (legal) veya tıp gibi domain'lerde iyi çalışması için **fine-tune** gerekebilir.
- **Exact match queries:** Ürün kodu, isim gibi aynı sözcüğün aranması gereken durumlarda keyword search daha iyidir; bu yüzden **BM25 + bi-encoder** (**hybrid search**) önerilir.

### 7.3 Reranking — Cross-Encoders

- **Cross-encoder**, query ve dokümanı **birlikte** alır (tek bir dizi olarak birleştirir) ve tek bir **relevance score** çıkarır.
- Bi-encoder'ın aksine her token'ın, diğer metindeki her token'la etkileşimini görebilir (tam self-attention, `[SEP]`'in iki yanı dahil).

![Cross-encoder: [CLS] query [SEP] document [SEP] tek dizi; query'deki "precise" dokümandaki "scientific", "accuracy" token'larına güçlü attend ediyor. h_[CLS] → Linear(768→1) → Sigmoid → relevance ∈ [0, 1]](../../../LLM/fig/p063_0.png)

Bi-encoder ile cross-encoder arasındaki tasarım uzayını ColBERT paper'ı dört şemayla özetler: (a) representation-based, bi-encoder'ın kendisi (query ve doküman tek vektörde buluşur); (c) all-to-all interaction, BERT cross-encoder'ı (her token her token'ı görür, en doğru ama en pahalı); (d) ColBERT'in **late interaction**'ı ise ikisinin ortası: query ve doküman ayrı encode edilir (doküman tarafı offline kalır) ama tek vektöre sıkıştırılmaz; her query token'ı için doküman token'ları arasında en yüksek benzerlik (MaxSim) alınıp toplanır. Bi-encoder'ın "compression bottleneck" limitine verilmiş doğrudan bir cevaptır.

![Neural IR'da query–doküman eşleştirme paradigmaları: (a) representation-based similarity, (b) query–document interaction, (c) all-to-all interaction (BERT), (d) late interaction (ColBERT, MaxSim + toplam).](../../../LLM/fig/paper_khattab2020_fig2.png)

> Figür: Khattab & Zaharia (2020), *ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT*, Figure 2 — [arXiv:2004.12832](https://arxiv.org/abs/2004.12832)


$$
\text{relevance}(q, d) = \sigma\left(\mathbf{w}^{\top} \mathbf{h}_{[\text{CLS}]} + b\right) \in [0, 1]
$$

- Cross-encoder pratikte çok yavaştır: her query için her aday dokümanı **ayrı ayrı** process etmesi gerekir. Bu yüzden sadece **kısa listeye (shortlist)** uygulanır.

| Property | Bi-Encoder | Cross-Encoder |
|---|---|---|
| Input format | Query ve doküman **ayrı ayrı**, bağımsız encode edilir | Query + doküman **tek bir dizi**de birleştirilir |
| Attention | Sadece her metnin **kendi içinde**; query doküman token'larını hiç görmez | **İki metin boyunca** tam self-attention |
| Output | İki embedding → cosine/dot similarity | Doğrudan tek bir skaler relevance skoru |
| Document pre-computation | Evet: tüm dokümanlar bir kez offline embed edilip vector DB'de saklanır | Hayır: query + doküman birlikte işlenmeli |
| Inference speed | Çok hızlı: ANN search, milyonlarca dokümanda < 10 ms | Yavaş: her (query, doc) çifti için bir forward pass, corpus boyutunda $O(n)$ |
| Accuracy | İyi; embedding compression bottleneck ile sınırlı | Mükemmel; ince ilişkileri yakalar |
| Typical corpus size | Milyonlardan milyarlarca dokümana | Onlarca – birkaç yüz aday (ilk aşamadan sonra) |
| Role in pipeline | **Stage 1** — recall'u maksimize et: geniş getir | **Stage 2** — precision'ı maksimize et: kısa listeyi yeniden sırala |
| Training input | Triplet'ler: (anchor, positive_doc, negative_doc) | Etiketli çiftler: (query, doc, relevance_score) |
| Training loss | MultipleNegativesRankingLoss, TripletLoss, CosineSimilarityLoss | BinaryCrossEntropyLoss, CrossEntropyLoss (graded relevance için) |
| Library class | `SentenceTransformer('model-name')` | `CrossEncoder('model-name')` |

Sentence-transformers ile cross-encoder (query için tüm corpus'u sıralama ve `predict` ile elle skor):

```python
from sentence_transformers import CrossEncoder

# 1. Load a pretrained CrossEncoder model
model = CrossEncoder("cross-encoder/stsb-distilroberta-base")

# We want to compute the similarity between the query sentence...
query = "A man is eating pasta."

# ... and all sentences in the corpus
corpus = [
    "A man is eating food.",
    "A man is eating a piece of bread.",
    "The girl is carrying a baby.",
    "A man is riding a horse.",
    "A woman is playing violin.",
    "Two men pushed carts through the woods.",
    "A man is riding a white horse on an enclosed ground.",
    "A monkey is playing drums.",
    "A cheetah is running behind its prey.",
]

# 2. We rank all sentences in the corpus for the query
ranks = model.rank(query, corpus)

# Print the scores
print("Query: ", query)
for rank in ranks:
    print(f"{rank['score']:.2f}\t{corpus[rank['corpus_id']]}")

# 3. Alternatively, you can also manually compute the score between two sentences
import numpy as np

sentence_combinations = [[query, sentence] for sentence in corpus]
scores = model.predict(sentence_combinations)

# Sort the scores in decreasing order to get the corpus indices
ranked_indices = np.argsort(scores)[::-1]
```

> Kaynak: [Quickstart — Cross Encoder](https://sbert.net/docs/quickstart.html#cross-encoder) — UKPLab/sentence-transformers `master`, [docs/quickstart.rst](https://github.com/UKPLab/sentence-transformers/blob/master/docs/quickstart.rst) (uyarlanmıştır: çıktı yorumları çıkarıldı; ilk sonuç "A man is eating food." 0.67)

### 7.4 Training Bi-Encoders and Cross-Encoders

- İkisi de **pre-trained BERT** (veya benzeri) ile başlar.
- Temel fark: **dataset'in nasıl kurulduğu** ve **hangi loss function**'ın kullanıldığı.

**Bi-encoder:** Veri olarak **(query, positive document)** çiftleri gerekir. Tipik loss **MultipleNegativesRankingLoss (MNRL)**:

1. **Compute similarity score:** Batch'teki her query'nin, batch'teki **tüm** pozitif dokümanlarla benzerliğini hesapla (diğer query'lerin pozitifleri bu query için **in-batch negative** olur).
2. **Apply softmax:** Bu skorları bir olasılık dağılımına çevir.
3. **Compute loss:** Doğru (kendi) dokümanın olasılığının negatif log'unu al (cross-entropy).

$$
\mathcal{L}_{\text{MNRL}} = -\frac{1}{N} \sum_{i=1}^{N} \log \frac{\exp\left(s \cdot \cos(q_i, d_i)\right)}{\sum_{j=1}^{N} \exp\left(s \cdot \cos(q_i, d_j)\right)}
$$

- $N$: batch boyutu; $d_i$: $q_i$'nin pozitifi; $s$: ölçek (sentence-transformers'ta varsayılan 20). Batch büyüdükçe negatif sayısı artar, öğrenme güçlenir.

```python
from datasets import load_dataset
from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer
from sentence_transformers.sentence_transformer.losses import MultipleNegativesRankingLoss

model = SentenceTransformer("microsoft/mpnet-base")

dataset = load_dataset("sentence-transformers/all-nli", "triplet")
train_dataset = dataset["train"].select(range(100_000))
eval_dataset = dataset["dev"]

loss = MultipleNegativesRankingLoss(model)

trainer = SentenceTransformerTrainer(
    model=model,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    loss=loss,
)
trainer.train()
```

> Kaynak: [Training Overview — Trainer, Sentence Transformers docs](https://sbert.net/docs/sentence_transformer/training_overview.html#trainer) — UKPLab/sentence-transformers `master`, [docs/sentence_transformer/training_overview.md](https://github.com/UKPLab/sentence-transformers/blob/master/docs/sentence_transformer/training_overview.md) (uyarlanmıştır: model card verisi, training arguments ve evaluator adımları çıkarıldı)

**Cross-encoder:** Veri olarak **(query, document, relevance_label)** üçlüsü gerekir.

**Binary Cross-Entropy Loss — adım adım:**

1. Model ham bir skor üretir; sigmoid ile $(0, 1)$ aralığına sıkıştırılır:

$$
p = \sigma(\text{score}) = \frac{1}{1 + e^{-\text{score}}}
$$

   - Ham skor 0 → $p = 0.5$; +3 → $p \approx 0.95$; −3 → $p \approx 0.047$.

2. Gerçek etiketle karşılaştırılır:

$$
\mathcal{L}_{\text{BCE}} = -\left[\, y \log p + (1 - y) \log (1 - p) \,\right]
$$

   - $y \in \{0, 1\}$ gerçek etiket. $y = 1$ iken sadece $\log p$, $y = 0$ iken sadece $\log(1-p)$ önemlidir.

**How to Get Hard Negatives for Your Own Dataset:** Kolay (rastgele) negatifler modele az şey öğretir; "neredeyse doğru ama yanlış" dokümanlar çok daha öğreticidir.

- **BM25 negatives:** Query'yle çok kelime paylaşan ama cevabı içermeyen dokümanlar.
- **Bi-encoder negatives:** Mevcut bir bi-encoder'ın üst sıralarda getirdiği ama pozitif olmayan dokümanlar (en zorları).
- **Random negatives:** Rastgele dokümanlar (kolay, ama çeşitlilik sağlar).

### 7.5 Two-Stage Pipeline

Bi-encoder ile cross-encoder birleştirilir:

1. **Retrieve (bi-encoder):** Query embed edilir → ANN search yapılır → milyonlarca dokümandan, **recall'u maksimize** ederek top ~100 aday seçilir.
2. **Rerank (cross-encoder):** Bu top-k aday **precision'ı maksimize** ederek yeniden sıralanır.
3. Final sonucumuz top 5 veya top 10 olur (Twitter'ın öneri algoritması gibi çok aşamalı "aday üret → sırala" mantığı).

### 7.6 Chunking Long Texts

- BERT tabanlı modeller en fazla **512 token** destekler; çoğu doküman daha uzundur. Bu yüzden embedding'den önce onları **chunk**'lara bölmeliyiz.
- Chunking stratejisinin retrieval kalitesine **doğrudan** etkisi var. 3 yaklaşım:
  1. **Sentence-level:** Her cümle ayrı chunk.
  2. **Paragraph / fixed windows:** Sabit uzunlukta pencereler veya paragraflar.
  3. **Overlapping chunks:** Cümleler numaralandırılıp $s_1 + s_2 + s_3$, $s_3 + s_4 + s_5$ gibi kesişen pencereler oluşturulur; sınırdaki bağlam kaybolmaz.
- Öneri: **3–8 cümlelik paragraph-level chunk** kullan, **1–2 cümle overlap** ile ve bağlam için **doküman başlığını her chunk'ın başına ekle**:
  - `"Interstellar (Film): It stars Matthew McConaughey..."`

```python
def chunk_sentences(title, sentences, size=5, overlap=2):
    """Cümle listesini overlap'li paragraf chunk'larına böler, başa başlık ekler."""
    step = size - overlap
    chunks = []
    for start in range(0, max(len(sentences) - overlap, 1), step):
        window = sentences[start:start + size]
        chunks.append(f"{title}: " + " ".join(window))
    return chunks

sents = [f"s{i}." for i in range(1, 10)]
for c in chunk_sentences("Interstellar (Film)", sents):
    print(c)
# Interstellar (Film): s1. s2. s3. s4. s5.
# Interstellar (Film): s4. s5. s6. s7. s8.
# Interstellar (Film): s7. s8. s9.
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 7.7 Retrieval-Augmented Generation (RAG)

- GPT, LLaMA gibi modeller akıcı metin üretir ama bilgileri **eğitim anında donmuştur** (knowledge cutoff) ve bazen **hallucination** yaparlar.
- **RAG** bu sorunu çözer: ilgili dokümanları **dinamik olarak retrieve** eder ve LLM'in prompt context'ine **inject** eder (Lewis et al., 2020). Ünite 6'daki "çalışma tezgahı" fikrinin sistemleşmiş hâli.

Orijinal RAG paper'ında (Lewis et al., 2020) bu fikir uçtan uca eğitilen bir modeldir: query encoder $q(x)$ sorguyu vektöre çevirir, **MIPS** (maximum inner product search) ile doküman index'inden top-$k$ doküman $z$ getirilir (retriever $p_\eta$, DPR tabanlı, non-parametric bellek), generator $p_\theta$ (BART) her doküman için cevap üretir ve sonuçlar dokümanlar üzerinden **marginalize** edilir. Aynı yapı soru cevaplama, fact verification ve Jeopardy soru üretimi için kullanılır. Bugünkü pratik RAG (yukarıdaki formül) bunun eğitimsiz, prompt tabanlı sadeleştirmesidir.

![RAG mimarisi: Query Encoder q(x) → MIPS ile Document Index'ten top-k doküman (Retriever p_η, non-parametric) → Generator p_θ (parametric) → dokümanlar üzerinden marginalize; q ve p_θ uçtan uca backprop ile eğitiliyor.](../../../LLM/fig/paper_lewis2020_fig1.png)

> Figür: Lewis et al. (2020), *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, Figure 1 — [arXiv:2005.11401](https://arxiv.org/abs/2005.11401)


$$
P(y \mid q) \approx P_{\text{LLM}}\left(y \mid q,\ \text{top-}k(\text{retrieve}(q))\right)
$$

```python
from sentence_transformers import SentenceTransformer, CrossEncoder

bi = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L6-v2")

corpus = ["BERT encoder-only modeldir.", "GPT decoder-only modeldir.", "CNN image işler."]
corpus_emb = bi.encode(corpus, normalize_embeddings=True)   # offline, bir kez

def build_prompt(question, k=2, final_k=1):
    q_emb = bi.encode(question, normalize_embeddings=True)
    scores = bi.similarity(q_emb, corpus_emb)[0]               # Stage 1: recall
    cand = scores.topk(k).indices.tolist()
    ranked = reranker.rank(question, [corpus[i] for i in cand])  # Stage 2: precision
    context = "\n".join(f"[{j+1}] {corpus[cand[r['corpus_id']]]}"
                        for j, r in enumerate(ranked[:final_k]))
    return ("Sadece aşağıdaki kaynaklara dayanarak cevapla; kaynakta yoksa 'bilmiyorum' de.\n"
            f"Kaynaklar:\n{context}\n\nSoru: {question}\nCevap (kaynak numarasıyla):")

print(build_prompt("GPT hangi mimariyi kullanır?"))
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (kullanılan `encode`, `similarity`, `rank` API'leri yukarıdaki resmî örneklerle aynıdır).

### 7.8 Advanced RAG Patterns

- **Simple RAG:** one query → one retrieval → one answer. Çoğu gerçekçi senaryoda **fail** eder. Aşağıdaki uzantılar bunu çözer:

1. **Query Rewriting:** Uzun, sohbet tarzı bir query'yi ("Geçen hafta belgesel izledim, yunuslar... acaba nerede yaşıyorlardı?") kısa, net bir query'ye çevirir: "Where do dolphins live?". Gereken gerçek bilgiyi çeker, **noise**'u azaltır.
2. **Multi-Query RAG:** Tek bir soru, **farklı dokümanlardaki** gerçekleri isteyebilir; tek bir retrieval query'si hepsini yakalayamayabilir. Birden fazla query atıp sonuçları birleştirmek faydalıdır.
3. **Multi-Hop RAG:** Bazı sorular **sequential reasoning** gerektirir: Adım 1'in cevabı Adım 2'de ne sorulacağını belirler; tüm query'leri baştan formüle edemezsin.

![Multi-hop RAG örneği: "2023'ün en büyük 3 otomobil üreticisi kim ve hepsi elektrikli araç üretiyor mu?" Hop 1: satışa göre en büyük üreticiler (Toyota, VW, Hyundai). Hop 2: her biri için ayrı EV sorgusu. Sonra tüm context birleştirilip final cevap üretiliyor.](../../../LLM/fig/p066_0.png)

| Pattern | Çözdüğü problem | Temel gereksinim |
|---|---|---|
| Query Rewriting | Uzun / sohbet tarzı query'ler | Niyeti çıkaran bir LLM prompt'u |
| Multi-Query RAG | Soru birden çok dokümandan gerçek istiyor | Alt query'leri baştan bilmek; sonuçları birleştirmek |
| Multi-Hop RAG | Sonraki query önceki cevaba bağlı | Yetenekli LLM; iteratif döngü |
| Hybrid Search | Exact ifadeler + semantik query'ler | BM25 + bi-encoder, **RRF** fusion |
| HyDE | Query ve doküman stilleri çok farklı | Varsayımsal bir cevap üret, onu embed et (Gao et al., 2022) |

Hybrid search'te iki sıralamayı birleştiren **Reciprocal Rank Fusion (RRF)** (Cormack et al., 2009):

$$
\text{RRF}(d) = \sum_{r \in R} \frac{1}{k + \text{rank}_r(d)}, \qquad k = 60
$$

- $R$: sıralayıcılar kümesi (BM25 ve bi-encoder); $\text{rank}_r(d)$: $d$'nin $r$ sıralamasındaki yeri. Skorların ölçeği farklı olsa da sadece **sıra** kullanıldığı için birleştirme güvenlidir.

### 7.9 Evaluation Metrics (Retrieval)

$$
\text{Precision@}k = \frac{\#\,\text{top-}k \text{ içindeki relevant dokümanlar}}{k}
\qquad
\text{Recall@}k = \frac{\#\,\text{top-}k \text{ içindeki relevant dokümanlar}}{R}
$$

**Mean Average Precision (MAP):**

$$
\text{AP} = \frac{1}{R} \sum_{k:\ \text{rel}(k) = 1} \text{Precision@}k
\qquad\qquad
\text{MAP} = \frac{1}{Q} \sum_{q=1}^{Q} \text{AP}(q)
$$

- $R$: bu query için toplam relevant doküman sayısı. Precision@k sadece relevant dokümanın göründüğü pozisyonlarda toplanır, sonra $R$'ye bölünür. MAP'teki "Mean", tüm $Q$ test query'si üzerinden ortalamadır; iki sistemi karşılaştırmak için tek bir sayı verir.

**nDCG:** **Graded relevance**'ı ölçer (dokümanlar "az / orta / çok" alakalı olabilir).

$$
\text{DCG@}k = \sum_{i=1}^{k} \frac{\text{rel}(i)}{\log_2(i + 1)}
\qquad\qquad
\text{nDCG@}k = \frac{\text{DCG@}k}{\text{IDCG@}k}
$$

- Payda $\log_2(i+1)$ "discount"tur: alt sıralardaki sonuçlar daha az katkı yapar. $\text{rel}(i) \in \{0, 1, 2, 3\}$ (alakasız / kısmen / alakalı / çok alakalı).
- IDCG = Ideal DCG: tüm relevant dokümanlar en üste mükemmel sıralansaydı alınacak DCG. nDCG her zaman $[0, 1]$; 1.0 = mükemmel sıralama.

**MRR:** İlk relevant dokümanın **nerede** bulunduğunu ölçer; sadece en üstteki relevant sonucu önemser.

$$
\text{RR} = \frac{1}{\text{rank of first relevant document}}
\qquad\qquad
\text{MRR} = \frac{1}{Q} \sum_{q=1}^{Q} \text{RR}(q)
$$

- İlk relevant rank 1'de → RR = 1.0; rank 2 → 0.5; rank 5 → 0.2; hiç bulunmazsa → 0.

| Metric | Ne ölçer? | Relevance modeli | Pozisyona duyarlı mı? | En uygun | Standart benchmark |
|---|---|---|---|---|---|
| Hit@k | Top-k'da herhangi bir relevant var mı? (query başına 0/1) | Binary | Hayır: nerede olduğu değil, bulunup bulunmadığı | RAG pipeline'ları: LLM cevap doğruluğunun tavanını belirler | Çoğu RAG paper'ı (Hit@1, Hit@5) |
| MRR | İLK relevant sonucun sırası | Binary | Evet: daha erken = daha iyi | Tek doğru cevabın olduğu QA, arama motorları | MS MARCO (MRR@10) |
| MAP | TÜM relevant sonuçlar üzerinden ortalama precision | Binary | Evet: tüm pozisyonlar önemli | Birden çok relevant dokümanlı görevler | TREC, eski IR benchmark'ları |
| nDCG@k | Graded relevance ile sıralama kalitesi | Graded (0/1/2/3) | Evet: logaritmik discount | Dokümanların alaka derecesi farklıysa; genel arama kalitesi | BEIR, MTEB (nDCG@10) |
| Precision@k | Top-k'nın ne kadarı relevant | Binary | Zayıf: sadece cutoff $k$'da | Hızlı sağlama, kullanıcıya dönük sonuç kalitesi | nDCG ile birlikte raporlanır |
| Recall@k | TÜM relevant'ların ne kadarı top-k'da | Binary | Hayır: sadece kapsama | Retriever'ın neyi kaçırdığı | RAG context recall |

Küçük bir hesap örneği (relevant = 1, sıralama `[0, 1, 0, 1, 1]`, toplam $R = 3$):

```python
import math

ranking = [0, 1, 0, 1, 1]   # 1 = relevant
R = 3

hits, ap = 0, 0.0
for k, rel in enumerate(ranking, start=1):
    if rel:
        hits += 1
        ap += hits / k            # Precision@k sadece relevant pozisyonlarda
ap /= R                           # (1/2 + 2/4 + 3/5) / 3 = 0.533

rr = 1 / (ranking.index(1) + 1)   # ilk relevant rank 2'de -> 0.5
dcg = sum(rel / math.log2(i + 1) for i, rel in enumerate(ranking, start=1))
idcg = sum(rel / math.log2(i + 1) for i, rel in enumerate(sorted(ranking, reverse=True), start=1))
print(round(ap, 3), rr, round(dcg / idcg, 3))   # 0.533 0.5 0.68
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 7.10 RAG Evaluations

Retrieval metrikleri retriever'ı ölçer; RAG'de ayrıca **üretilen cevabı** ölçmek gerekir (Ragas çerçevesi, Es et al., 2023):

| Metrik | Soru |
|---|---|
| **Faithfulness** | Cevap, getirilen dokümanlardaki bilgilerden mi üretilmiş, yoksa hallucinate mi ediyor? |
| **Answer Relevance** | Cevap gerçekten kullanıcının sorusunu cevaplıyor mu? |
| **Context Precision** | Getirilen chunk'ların ne kadarı gerçekten işe yarıyor (ve üst sıralarda mı)? |
| **Context Recall** | Soruyu cevaplamak için gereken tüm gerçekler getirilen context'te var mı? |

### Sık yapılan hatalar / sınav tuzakları

- Mean pooling'de padding'i ortalamaya katmak: `attention_mask` ile ağırlıklandır.
- Normalize etmeden dot product kullanıp "cosine" sanmak: sadece L2-normalize vektörlerde eşittir.
- Cross-encoder'ı tüm corpus'a uygulamak: $O(n)$ forward pass; sadece shortlist'e uygula.
- Cross-encoder'la doküman embedding'lerini önceden hesaplamaya çalışmak: mümkün değil, query'ye bağlı.
- Tüm dokümanları prompt'a yapıştırmak (Pratik 6-C): context şişer, maliyet artar, model "lost in the middle" olur; top-k + rerank + kaynak sınırı gerekir.
- MRR ile MAP'i karıştırmak: MRR sadece **ilk** relevant'a bakar; MAP tüm relevant'lara.
- nDCG'de discount'u $\log_2(i)$ yazmak: doğrusu $\log_2(i + 1)$ (ilk sırada payda 1 olur).

### Endüstride

- Embedding + rerank: `sentence-transformers` (SentenceTransformer, CrossEncoder), embedding API'leri; model seçimi için MTEB leaderboard.
- Vektör arama: FAISS, Milvus, Qdrant, Weaviate, pgvector (PostgreSQL); büyük ölçekte HNSW/IVF gibi ANN index'leri.
- Hybrid search: Elasticsearch/OpenSearch BM25 + dense vektör, RRF ile birleştirme.
- Orkestrasyon: LangChain, LlamaIndex; değerlendirme: Ragas, BEIR.

### Pratik

#### Araya Pratik 6: Semantic Search, Cross-Encoder ve RAG

**06-A — Kısa Hatırlatma**

- Bi-encoder query ve dokümanı ayrı encode eder: hızlı retrieval.
- Cross-encoder query+dokümanı birlikte okur: yavaş ama daha doğru rerank.
- RAG: retrieve edilen context LLM promptuna eklenir; kaynak ve faithfulness kontrolü önemlidir.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | Query embedding çıkar | [U06-P1: ______] |
| 2 | Vector DB top-k döndürür | [U06-P2: ______] |
| 3 | Cross-encoder rerank yapar | [U06-P3: ______] |
| 4 | Context prompta eklenir | [U06-P4: ______] |
| 5 | LLM kaynaklı cevap üretir | [U06-P5: ______] |

Cevap Anahtarı: P1=query embedding; P2=top-k; P3=rerank; P4=augmented prompt; P5=grounded answer

**06-B — Kritik Kodlar (Boşluklu)**

```python
from sentence_transformers import SentenceTransformer, util, CrossEncoder

query = 'BERT ile GPT farkı nedir?'
docs = ['BERT encoder-only modeldir.', 'GPT decoder-only modeldir.', 'CNN image işler.']
bi = SentenceTransformer('[U06-01: ______]')
q = bi.encode([U06-02: ______], normalize_embeddings=True)
d = bi.encode(docs, normalize_embeddings=True)
scores = util.[U06-03: ______](q, d)[0]
top_ids = torch.topk(scores, k=[U06-04: ______]).indices.tolist()
pairs = [[query, docs[i]] for i in top_ids]
reranker = CrossEncoder('[U06-05: ______]')
rerank_scores = reranker.[U06-06: ______](pairs)
```

Cevap Anahtarı: U06-01=all-MiniLM-L6-v2; U06-02=query; U06-03=cos_sim; U06-04=2; U06-05=cross-encoder/ms-marco-MiniLM-L-6-v2 gibi; U06-06=predict

**06-C — Output / Davranış Tahmini**

```python
docs = [('d1', 0.22), ('d2', 0.91), ('d3', 0.64)]
top2 = sorted(docs, key=lambda x: x[1], reverse=True)[:2]
print([d for d, s in top2])
```

Cevap Anahtarı: `['d2', 'd3']`

**Kod Hatası ve Nedeni**

```python
prompt = question + '\n'.join(all_documents)
answer = llm.generate(prompt)
```

Cevap Anahtarı: Tüm belgeleri eklemek context'i şişirir; top-k retrieval, reranking ve kaynak sınırı gerekir.

**06-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | Semantic Search, Cross-Encoder ve RAG konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | Bi-encoder query ve dokümanı ayrı encode eder: hızlı retrieval. | | |
| 3 | Semantic Search, Cross-Encoder ve RAG için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | Semantic Search, Cross-Encoder ve RAG sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. Semantic Search, Cross-Encoder ve RAG ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**06-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | Bi-encoder query ve dokümanı ayrı encode eder: hızlı retrieval ________. |
| 2 | Cross-encoder query+dokümanı birlikte okur: yavaş ama daha doğru rerank ________. |
| 3 | RAG: retrieve edilen context LLM promptuna eklenir; kaynak ve faithfulness kontrolü önemlidir ________. |
| 4 | Semantic Search, Cross-Encoder ve RAG pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) Bi-encoder query ve dokümanı ayrı encode eder; 2) Cross-encoder query+dokümanı birlikte okur; 3) RAG; 4) rerank

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Robertson, S., & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond.* Foundations and Trends in IR. [DOI:10.1561/1500000019](https://doi.org/10.1561/1500000019)
- Reimers, N., & Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.* EMNLP. [arXiv:1908.10084](https://arxiv.org/abs/1908.10084)
- Karpukhin, V., et al. (2020). *Dense Passage Retrieval for Open-Domain Question Answering.* EMNLP. [arXiv:2004.04906](https://arxiv.org/abs/2004.04906)
- Khattab, O., & Zaharia, M. (2020). *ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT.* SIGIR. [arXiv:2004.12832](https://arxiv.org/abs/2004.12832)
- Nogueira, R., & Cho, K. (2019). *Passage Re-ranking with BERT.* [arXiv:1901.04085](https://arxiv.org/abs/1901.04085)
- Henderson, M., et al. (2017). *Efficient Natural Language Response Suggestion for Smart Reply* (MultipleNegativesRankingLoss'un dayanağı). [arXiv:1705.00652](https://arxiv.org/abs/1705.00652)
- Lewis, P., et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.* NeurIPS. [arXiv:2005.11401](https://arxiv.org/abs/2005.11401)
- Gao, L., Ma, X., Lin, J., & Callan, J. (2022). *Precise Zero-Shot Dense Retrieval without Relevance Labels* (HyDE). [arXiv:2212.10496](https://arxiv.org/abs/2212.10496)
- Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods.* SIGIR. [DOI:10.1145/1571941.1572114](https://doi.org/10.1145/1571941.1572114)
- Thakur, N., et al. (2021). *BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models.* [arXiv:2104.08663](https://arxiv.org/abs/2104.08663)
- Es, S., James, J., Espinosa-Anke, L., & Schockaert, S. (2023). *RAGAS: Automated Evaluation of Retrieval Augmented Generation.* [arXiv:2309.15217](https://arxiv.org/abs/2309.15217); [Ragas metrics](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/)
- Liu, N. F., et al. (2024). *Lost in the Middle: How Language Models Use Long Contexts.* TACL. [arXiv:2307.03172](https://arxiv.org/abs/2307.03172)
- Johnson, J., Douze, M., & Jégou, H. (2019). *Billion-scale similarity search with GPUs* (FAISS). [arXiv:1702.08734](https://arxiv.org/abs/1702.08734)
