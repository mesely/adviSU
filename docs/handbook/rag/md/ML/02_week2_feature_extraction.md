---
course: ML
course_title: "Machine Learning (CS 412)"
title: "Week 2 — Feature Extraction, Feature Selection and Evaluation"
language: tr
source: ML/02_week2_feature_extraction.md
covers:
  - "Text representation: Bag of Words, Vector Space Model, preprocessing, TF-IDF, word embeddings, transformers"
  - "Image features (Harris, Haar, CNN) ve network features (degree, density, clustering, connectivity, centrality)"
  - "Feature selection: filters, wrappers, embedded (LASSO) yöntemler"
  - "Evaluation: confusion matrix, precision / recall / F1, ROC–AUC, baseline (dummy) error"
  - "Train / validation / test split, (stratified) cross-validation, discriminative vs generative"
sections:
  - {line: 46, title: "The Bag of Words Representation"}
  - {line: 55, title: "Vector Space Models (VSM)"}
  - {line: 77, title: "Text Preprocessing"}
  - {line: 88, title: "TF-IDF Representation"}
  - {line: 154, title: "Deep Learning Approaches to Learn Representations"}
  - {line: 192, title: "Low-Level Vision Features"}
  - {line: 233, title: "Network Data"}
  - {line: 347, title: "Are These Features / Properties / Covariates All Relevant?"}
  - {line: 354, title: "Feature Selection Approaches"}
  - {line: 508, title: "Generalization Error"}
  - {line: 512, title: "Misclassification Rate and Confusion Matrix"}
  - {line: 599, title: "How About Continuous Scores?"}
  - {line: 613, title: "Area Under the Curve (ROC–AUC)"}
  - {line: 657, title: "Baseline Error"}
  - {line: 690, title: "Train / Test / Validation Split"}
  - {line: 700, title: "Cross-Validation"}
  - {line: 745, title: "Discriminative vs Generative Approaches"}
  - {line: 752, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 761, title: "Endüstride"}
  - {line: 768, title: "Kaynaklar"}
---

## Week 2 — Feature Extraction, Feature Selection and Evaluation

**Bu bölümde:**

- Text representation: Bag of Words, Vector Space Model, preprocessing, TF-IDF, word embeddings, transformers
- Image features (Harris, Haar, CNN) ve network features (degree, density, clustering, connectivity, centrality)
- Feature selection: filters, wrappers, embedded (LASSO) yöntemler
- Evaluation: confusion matrix, precision / recall / F1, ROC–AUC, baseline (dummy) error
- Train / validation / test split, (stratified) cross-validation, discriminative vs generative

### The Bag of Words Representation

The text in the left panel of the slide is a sample movie review, where the user expresses opinions about the movie's sweetness, satire, dialogue, adventure, and more.

- **BoW** works by converting text into a collection of words without considering grammar or word order. It counts the frequency of each word in the document.
- Each word is treated as an independent entity and placed in a "bag", where word occurrences are counted, producing a list of the words and their respective frequencies. For example, the word "it" appears 6 times, while "whimsical" appears just once.

This method is simple but lacks contextual understanding, which can be a limitation in more complex tasks, such as understanding the meaning of a sentence.

### Vector Space Models (VSM)

The Vector Space Model converts text documents into a vector representation, similar to BoW but with a focus on the spatial (geometric) relationships between documents.

![Document–term matrix for three short documents](../../../ML/fig/image22.png)

- Each document is turned into a vector, where each dimension corresponds to a specific word. For three documents ("I like this article", "I like medium", and "I like data"), the presence or absence of words in each document is indicated by 1s and 0s.
- Cosine similarity is used to measure the angle between document vectors (or a document and a query $\mathbf{q}$) to determine their similarity. Documents that share more words will have vectors pointing in a similar direction, and their cosine similarity will be closer to 1:

$$
\cos(\mathbf{d}_j,\mathbf{q}) = \frac{\mathbf{d}_j\cdot\mathbf{q}}{\|\mathbf{d}_j\|\,\|\mathbf{q}\|} = \frac{\sum_{i=1}^{N} w_{i,j}\,w_{i,q}}{\sqrt{\sum_{i=1}^{N} w_{i,j}^2}\,\sqrt{\sum_{i=1}^{N} w_{i,q}^2}}
$$

  Burada $w_{i,j}$: $i$. terimin $j$. dokümandaki ağırlığı (0/1, count ya da TF-IDF).

![Document vectors d1, d2 and query q; angles between them](../../../ML/fig/image23.png)

- **Limitations:**
  - **Loss of context:** Word order is not considered, meaning that "I like data" and "data like I" would be treated identically, although they convey different meanings.
- **Possible Improvements:**
  - **Word embeddings** (such as Word2Vec or GloVe) could be used to capture the semantic meaning of words by representing words in a continuous vector space where similar words are closer to each other.

### Text Preprocessing

- **Stopword Removal:** Removing common words (like "a", "an", "the") that do not add significant meaning to the text, helping focus on the more important words.
  - Example: "The boy is playing in the park" → "boy playing park"
- **Stemming:** Reducing words to their root form, which is not necessarily a valid word but a common base.
  - Example: "running" → "run", "saw" → "saw"
- **Lemmatization:** Similar to stemming, but the reduced form is a valid dictionary word, considering context (e.g., noun vs verb forms).
  - Example: "better" (adjective) → "good", "saw" (verb) → "see"
- **N-grams:** Dividing a text into chunks of consecutive words or tokens.
  - Example: For "boy playing ball", 2-grams are ("boy playing", "playing ball").

### TF-IDF Representation

TF-IDF (Term Frequency – Inverse Document Frequency) represents words numerically based on how frequently they appear in a document and across a set of documents.

- **Term Frequency (tf):** How frequently a word appears in a document relative to the total number of words in that document:

$$
\text{tf}(t,d) = \frac{\text{count of } t \text{ in } d}{\text{total number of words in } d}
$$

- **Document Frequency (df):** $\text{df}(t)$ = number of documents containing the term $t$.
- **Inverse Document Frequency (idf):** Reduces the weight of common terms by focusing on terms that appear in fewer documents ($N$ = toplam doküman sayısı):

$$
\text{idf}(t) = \log\frac{N}{\text{df}(t)}
\qquad
\text{tf-idf}(t,d) = \text{tf}(t,d)\times\text{idf}(t)
$$

- Not: scikit-learn varsayılan olarak "smooth" versiyonu kullanır: $\text{idf}(t) = \log\frac{1+n}{1+\text{df}(t)} + 1$ ve sonra her doküman vektörünü L2-normalize eder.

```python
>>> vectorizer = CountVectorizer()
>>> vectorizer
CountVectorizer()

>>> corpus = [
...     'This is the first document.',
...     'This is the second second document.',
...     'And the third one.',
...     'Is this the first document?',
... ]
>>> X = vectorizer.fit_transform(corpus)
>>> X
<Compressed Sparse...dtype 'int64'
  with 19 stored elements and shape (4, 9)>
>>> vectorizer.get_feature_names_out()
array(['and', 'document', 'first', 'is', 'one', 'second', 'the',
       'third', 'this'], ...)

>>> X.toarray()
array([[0, 1, 1, 1, 0, 0, 1, 0, 1],
       [0, 1, 0, 1, 0, 2, 1, 0, 1],
       [1, 0, 0, 0, 1, 0, 1, 1, 0],
       [0, 1, 1, 1, 0, 0, 1, 0, 1]]...)
```

```python
>>> bigram_vectorizer = CountVectorizer(ngram_range=(1, 2),
...                                     token_pattern=r'\b\w+\b', min_df=1)
>>> analyze = bigram_vectorizer.build_analyzer()
>>> analyze('Bi-grams are cool!') == (
...     ['bi', 'grams', 'are', 'cool', 'bi grams', 'grams are', 'are cool'])
True
```

```python
>>> from sklearn.feature_extraction.text import TfidfVectorizer
>>> vectorizer = TfidfVectorizer()
>>> vectorizer.fit_transform(corpus)
<Compressed Sparse...dtype 'float64'
  with 19 stored elements and shape (4, 9)>
```

> Kaynak: [Feature extraction — Text feature extraction](https://scikit-learn.org/stable/modules/feature_extraction.html) — scikit-learn 1.10 User Guide (`CountVectorizer` `sklearn.feature_extraction.text`'ten import edilir)

### Deep Learning Approaches to Learn Representations

- **Word Embeddings (Word2Vec, GloVe):**
  - Word embeddings represent words in a continuous vector space where similar words are closer to each other.
  - **Sliding Window Across Text:** "Thou shalt not make a machine in the likeness of a human mind" — a sliding window moves across this sentence and defines the context of a target word. For example, if the target word is "machine," the window might include words like "make," "a," "in," and "the."
  - **CBOW (Continuous Bag of Words):** Predicts a word given its context.
  - **Skip-gram:** Predicts context words based on a given word.
  - **Negative Sampling:** A technique to make training faster by sampling a few negative (non-context) examples instead of computing a softmax over the whole vocabulary.

![Sliding window over running text and the resulting (input, output) dataset](../../../ML/fig/image24.png)

![word2vec'in iki mimarisi: CBOW bağlamdan merkez kelimeyi, Skip-gram merkez kelimeden bağlamı tahmin eder.](../../../ML/fig/paper_mikolov2013_fig1.png)

> Figür: Mikolov et al. (2013), *Efficient Estimation of Word Representations in Vector Space*, Figure 1 — [arXiv:1301.3781](https://arxiv.org/abs/1301.3781)

Figürde solda CBOW: $w(t-2), \dots, w(t+2)$ bağlam kelimelerinin vektörleri toplanıp (SUM) $w(t)$ tahmin ediliyor. Sağda Skip-gram tam tersi: tek bir $w(t)$'den çevresindeki 4 kelime tahmin ediliyor. Yukarıdaki sliding window, bu (input, output) çiftlerini üreten adımdır.

- **Contextual models (ELMo, BERT, GPT-3, T5):**
  - These models produce a different vector for a word depending on its sentence context. BERT is a bidirectional Transformer (looks both left and right), GPT is a left-to-right Transformer, and ELMo is based on bidirectional LSTMs (not a Transformer).
  - A common way to use BERT as a feature extractor is to concatenate or sum the hidden layers (e.g., the last four) to obtain more nuanced word representations.

In both approaches, embeddings help capture the context of words and their semantic meanings. For instance, the word "stick" could be understood differently depending on its context ("Let's stick together" vs "Hold the stick").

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

> Kaynak: [models.word2vec – Word2vec embeddings](https://radimrehurek.com/gensim/models/word2vec.html) — gensim 4.3.3

### Low-Level Vision Features

![Object classification pipeline: input → preprocessing → feature extraction → classifier](../../../ML/fig/image25.png)

The pipeline of object classification in low-level vision tasks:

- **Input Image:** The process begins with an input image (here, a motorcycle).
- **Preprocessing:** Basic image manipulations are applied, such as geometric transformations (rotations, scaling) or blurring, to reduce noise and make it easier for models to identify features.
- **Feature Extraction:** The key aspects or "features" of the image, such as parts of the motorcycle (wheels, seat, handlebars), are identified and extracted to form a feature vector.
- **Classification:** A classifier is applied to predict what the image represents. In this example, the model gives scores: 0.85 for motorcycle, 0.14 for car, and 0.14 for dog (bunlar sınıf başına bağımsız skorlar; softmax olasılığı olsaydı toplamları 1 olurdu).

This pipeline helps machines identify and classify objects based on distinctive visual features, using a combination of preprocessing and feature extraction steps.

#### Harris Corner Detection

Harris corner detection identifies "corners" in an image where changes in intensity occur in multiple directions (pencereyi her yöne kaydırıp intensity değişimine bakar).

- **Flat region:** No intensity change in any direction.
- **Edge:** Intensity changes in one direction but remains constant along the edge direction.
- **Corner:** Significant intensity changes in all directions.

![Flat, edge and corner regions](../../../ML/fig/image26.png)

#### Haar Cascades for Face Detection

The Haar Cascade technique (Viola & Jones, 2001) uses different "masks" (black and white rectangles) to detect features of faces in images. These rectangular features capture contrast between areas like the eyes, nose, and cheeks (feature değeri = beyaz bölge piksel toplamı − siyah bölge piksel toplamı). The presence of such contrast helps classify whether a region of the image is likely to contain a face.

![Haar-like features on a face image](../../../ML/fig/image27.png)

#### Convolutional Neural Networks (CNNs)

The CNN example illustrates how features are extracted hierarchically from an image (VGG-16 on a cat image).

![VGG-16: features → prediction "Egyptian cat" 95%](../../../ML/fig/image28.png)

- **Input:** The image of a cat goes through several layers of convolutional filters that extract features like edges, textures, and parts of the object.
- **Feature Extraction:** By applying convolutional filters and pooling layers, CNNs progressively abstract the image from lower-level (edges) to higher-level representations (entire objects).
- **Classification:** After extracting the features, the network predicts that the image most likely contains an "Egyptian cat" with 95% probability.

CNNs are widely used in image recognition tasks; they learn feature hierarchies that make them powerful for visual data analysis (ayrıntı: Week 8).

### Network Data

#### Network Types

![Undirected, directed, weighted + directed, weighted + bipartite, multiplex](../../../ML/fig/image29.png)

#### Representation for Network Data

![Adjacency matrices for simple, weighted-directed and multiplex networks](../../../ML/fig/image30.png)

- The square adjacency matrix represents the network: black squares indicate connections between two nodes (e.g., A–B and B–C).
- For a multiplex network, the adjacency matrix has blocks: the red block shows the connections among the red-layer nodes, the blue block the connections among the blue-layer nodes, and the dashed green parts represent the connections between layers.

#### Network Properties

- **Degree:** The number of connections a node has with other nodes. In directed networks:
  - **In-degree:** Number of incoming edges to a node.
  - **Out-degree:** Number of outgoing edges from a node.
- **Strength:** The sum of the weights of the edges attached to a node.
- **Density:** How connected the nodes in a network are: the fraction of existing edges $L$ to the maximum possible number of edges:

$$
\text{density} = \frac{L}{L_{\max}}, \qquad L_{\max} = \frac{N(N-1)}{2}\ \ \text{(undirected)}, \qquad L_{\max} = N(N-1)\ \ \text{(directed)}
$$

#### Degree Distribution

- The degree distribution shows how many nodes in a network have a certain degree. For example, if three nodes have two connections each, degree 2 will have a frequency of 3.
- In real networks, most nodes have a low degree, but a few have a very high degree (**hubs**).
- **Real networks are sparse:** In large real-world networks, the number of edges is far smaller than $L_{\max}$; the majority of nodes have low degrees and only a few nodes are highly connected.

#### Clustering Coefficient

The clustering coefficient measures how close a node's neighbors are to being a complete clique (fully connected). It shows how clustered the local neighborhood of a node is.

- **Local Clustering Coefficient** of vertex $v_i$ with degree $k_i$:

$$
C_i = \frac{\#\text{ edges between neighbors of } v_i}{\#\text{ possible edges between neighbors of } v_i} = \frac{2\,L_i}{k_i(k_i-1)}
$$

  - If a node has 3 neighbors and all 3 are connected to each other, $C_i = 1$; with 1 of the 3 possible neighbor edges, $C_i = 1/3$; with none, $C_i = 0$.
  - Kendi notum: ikinci şekilde düğümlere A (mavi), B, C, D dersek A'nın komşu çiftleri BAC, CAD, BAD — yani 3 olası üçlü (triplet); bunlardan sadece birinde komşular bağlı → $1/3$.

![Local clustering coefficient: c = 1, 1/3, 0](../../../ML/fig/image31.png)

- **Global clustering coefficient** and **average clustering coefficient**:

$$
C = \frac{3\times\text{number of triangles}}{\text{number of all connected triplets}}, \qquad \bar{C} = \frac{1}{n}\sum_{i=1}^{n} C_i
$$

```python
>>> G = nx.complete_graph(5)
>>> print(nx.clustering(G, 0))
1.0
>>> print(nx.clustering(G))
{0: 1.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0}
```

> Kaynak: [networkx.algorithms.cluster.clustering](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.cluster.clustering.html) — NetworkX 3.7 (`import networkx as nx`)

#### Connectivity

Graph connectivity, particularly in undirected graphs, examines how vertices are linked by paths.

- **Connected Graph:** Any two vertices can be joined by a path (direct or indirect).
- **Disconnected Graph:** Consists of two or more **connected components**. Each component behaves as a smaller, isolated graph within the larger structure.
- **Bridge:** An edge that, if removed, disconnects the graph. In the slide example, the edge between A and F acts as a bridge; removing it splits the graph into two components.
- **Giant Component:** The largest connected component in the graph. In large networks like social media, a large portion of the nodes is interconnected in the giant component, while smaller components exist separately.
- **Isolates:** Strictly, an isolate is a node with degree 0; more loosely, nodes or small components disconnected from the giant component (e.g., F and G after the bridge is removed).

#### Centrality Measures

- **Betweenness Centrality:** How often a node lies on the shortest paths between other nodes. A node with high betweenness acts as a bridge or bottleneck.
  - Example: In a road network, intersections that lie on many shortest paths are critical for traffic flow.
- **Closeness Centrality:** Based on the average distance from a node to all other nodes (inverse of it). A node with a small average distance is more central.
  - Example: In a network of emergency services, a centrally located station can reach all parts of the network faster.
- **Eigenvector Centrality:** Considers not only how connected a node is but also how connected its neighbors are. Nodes connected to high-scoring nodes score higher.
  - Example: A popular person connected to other popular people is considered more central.
- **Degree Centrality:** Simply counts the number of direct connections a node has.
  - Example: In a social network, someone who has many friends is central by degree.
- **Harmonic Centrality:** Sum of inverse distances $\sum_{j} 1/d(i,j)$; nodes with shorter paths to others score higher (and it works on disconnected graphs).
  - Example: In communication networks, a node that can quickly reach others is important.
- **Katz Centrality:** A variant of eigenvector centrality that counts all walks to a node, attenuating longer walks by a factor $\alpha^k$ (so immediate neighbors weigh most) and giving every node a baseline score $\beta$.
  - Example: Often used in social networks to measure influence based on direct and indirect contacts.

```python
>>> G = nx.path_graph(3)
>>> nx.betweenness_centrality(G, normalized=False, endpoints=False)
{0: 0.0, 1: 1.0, 2: 0.0}
>>> nx.betweenness_centrality(G, normalized=False, endpoints=True)
{0: 2.0, 1: 3.0, 2: 2.0}
```

> Kaynak: [networkx betweenness_centrality](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.centrality.betweenness_centrality.html) — NetworkX 3.7, Examples bloğundan ilk satırlar

```python
>>> G = nx.path_graph(4)
>>> centrality = nx.eigenvector_centrality(G)
>>> sorted((v, f"{c:0.2f}") for v, c in centrality.items())
[(0, '0.37'), (1, '0.60'), (2, '0.60'), (3, '0.37')]
```

> Kaynak: [networkx eigenvector_centrality](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.centrality.eigenvector_centrality.html) — NetworkX 3.7

#### Most "Interesting" Node

"Interesting" is subjective and depends on the type of network and the centrality measure:

- In social networks, an influential person can be considered interesting.
- In transportation networks, a critical road might be most important.
- In medical networks, the right drug for treating a disease could be critical.

### Are These Features / Properties / Covariates All Relevant?

- **Excessive Features:** We may have more features than needed, and not all of them are equally important for model performance.
- **Model Performance:** Using relevant features improves a model's ability to generalize.
- **More Features than Samples:** In domains like bioinformatics or text classification, it is common to have more features than data points ($d \gg N$).
- **Finding a Relevant Subset:** Irrelevant or redundant features can affect the model negatively, so the challenge is finding the most relevant ones.

### Feature Selection Approaches

- **Filters:** Statistical methods rank/filter features based on their discriminative power (e.g., variance, correlation with the target), independent of the model.
- **Wrappers:** Feature subsets are evaluated by training the model itself (forward selection, backward elimination).
- **Embedded Models:** Some models intrinsically perform feature selection or weighting during training (e.g., LASSO, tree importances).

#### Filters as Selection Criteria

- **Fast Approach:** Filters are a fast method for feature evaluation.
- **Statistical Tests:** Features are ranked and selected based on statistical tests like Chi-square, correlation, or mutual information with the target variable.

#### Individual Feature Irrelevance

If the probability distribution of a feature $X_i$ is the same for every class label, the feature does not provide any information to differentiate between the classes:

$$
P(X_i, Y) = P(X_i)P(Y) \;\Leftrightarrow\; P(X_i \mid Y) = P(X_i) \;\Rightarrow\; P(X_i \mid Y=1) = P(X_i \mid Y=-1)
$$

![Same density of X_i for Y=1 and Y=-1: irrelevant feature](../../../ML/fig/image33.png)

#### Individual Feature Relevance

$X_i$ has different distributions for $Y = 1$ and $Y = -1$ (different means $\mu_+$, $\mu_-$). This difference indicates that $X_i$ is useful for predicting the class label. The ROC curve on the left shows the sensitivity vs (1 − specificity) trade-off when thresholding $X_i$ alone, and the area under the curve (AUC) measures the relevance of this single feature (AUC = 0.5 → irrelevant).

![ROC/AUC of a single feature and its class-conditional distributions](../../../ML/fig/image34.png)

#### Correlation and Mutual Information

- **Correlation ($R$):** Measures the **linear** relationship between two variables $X$ and $Y$. $R = 1$ is perfect positive linear correlation, $-1$ perfect negative, and $0$ no linear relationship.
- **Mutual Information (MI):** Captures any kind of dependency between the variables:

$$
I(X;Y) = \sum_{x}\sum_{y} p(x,y)\log\frac{p(x,y)}{p(x)p(y)}
$$

  In the slide's first example $R = 0.02$ and $MI = 1.03$ nat: the low correlation indicates almost no linear relationship, but the clearly non-zero MI shows a strong non-linear relationship.

![R vs MI on non-linear dependencies](../../../ML/fig/image35.png)

- Bunu şöyle düşün: predicting plant growth from temperature. Temperature ($X$) and growth ($Y$) might not have a simple linear relationship (so $R$ is close to zero), but an intricate non-linear relationship that mutual information can uncover.

#### Univariate Selection May Fail

In the left plot, features $x_1$ and $x_2$ are jointly important for predicting the target, but looking at each feature individually (the projections on the axes), you might not see the importance of $x_1$ or $x_2$. In the right plot (XOR-like pattern), each feature alone is useless and only their combination separates the classes — individual (univariate) selection fails to capture the combined effect.

![Univariate selection may fail](../../../ML/fig/image36.png)

#### Filters vs Wrappers

Main goal: rank subsets of useful features.

![Filter: all features → filter → subset → predictor; Wrapper: multiple subsets evaluated by the predictor](../../../ML/fig/image37.png)

- **Filter Methods:** Use statistical techniques to rank features based on their relationship with the target variable. They do not involve model training, making them computationally efficient (Chi-square, correlation).
  - **Disadvantage:** They don't consider how features interact when used together in a model.
- **Wrapper Methods:** Train a machine learning model on various subsets of features and evaluate the performance to select the best subset. They consider interactions between features, but are computationally expensive.
  - **Advantages:** Usually more accurate, because they evaluate the actual model's performance; best for complex problems where interactions between features are important (derste Mitchell'in örneği).
  - **Disadvantages:** Computationally expensive and prone to overfitting (to the validation data) because of the repeated model training.

#### Wrapper Approach: Feature Subset Creation

- **Sequential Forward Selection:** Progressively adds the feature that improves performance most. Since you start with a specific feature and add others greedily, you may miss some feature combinations. E.g., you started by adding $x_1$, but $x_3$ and $x_5$ together were the perfect combination.
- **Recursive Backward Elimination:** Features are progressively removed if they do not contribute significantly to the model's performance.
- **Simulated Annealing & Genetic Algorithms:** Random olarak bazı feature'ları silip bazılarını eklediği için, örneğin $x_1$ ile $x_5$ çok iyi bir combined feature oluyorsa onu kaçırma şansımız azalıyor.

![Forward mı backward mı? Üç değişkenin ikili scatter plot'ları ve köşegende tek değişkenli histogramlar.](../../../ML/fig/paper_guyon2003_fig4.png)

> Figür: Guyon & Elisseeff (2003), *An Introduction to Variable and Feature Selection*, JMLR 3, Figure 4 — [JMLR açık PDF](https://www.jmlr.org/papers/volume3/guyon03a/guyon03a.pdf)

Figürde köşegendeki histogramlar her değişkenin tek başına ne kadar ayırdığını, diğer paneller ikili kombinasyonları gösteriyor. Paper'daki örnekte üçüncü değişken tek başına en iyi ayıran olduğu için (sağ alt histogram) forward selection önce onu seçer; oysa diğer iki değişken birlikte, üçüncüyü içeren her ikiliden daha iyi ayırır — bu durumda backward elimination daha iyi sonuç verebilir. Yani greedy sıra seçimi sonucu değiştirir — yukarıdaki "$x_3$ ile $x_5$ birlikte" uyarısının aynısı.

#### Model-Based (Embedded) Selection

- **Principle:** The feature selection process is integrated into model training; the model itself determines which features are important during learning.
- **Example: Logistic LASSO.** LASSO (Least Absolute Shrinkage and Selection Operator; Tibshirani, 1996) adds L1 regularization to logistic regression. The penalty on the sum of the absolute values of the coefficients forces some weights to become exactly zero, effectively removing those features.

$$
f(\mathbf{x}) = \frac{1}{1+e^{-\mathbf{w}^T\mathbf{x}}}
$$

$$
E = -\sum_{i=1}^{N}\Big[y_i\log f(\mathbf{x}_i) + (1-y_i)\log\big(1-f(\mathbf{x}_i)\big)\Big] + \lambda\sum_{f=1}^{d}|w_f|
$$

- **Cross-entropy loss** (first term): measures how well the model predicts the target class.
- **Regularization term** (second term): encourages sparsity by penalizing the absolute size of weights, forcing some to be zero; $\lambda$ controls how many features survive.
- **Pros:** Features are selected during learning — no separate feature selection step.
- **Cons:** Training cost grows with data size and the regularization path ($\lambda$) must be tuned (genelde cross-validation ile).

```python
>>> from sklearn.feature_selection import VarianceThreshold
>>> X = [[0, 0, 1], [0, 1, 0], [1, 0, 0], [0, 1, 1], [0, 1, 0], [0, 1, 1]]
>>> sel = VarianceThreshold(threshold=(.8 * (1 - .8)))
>>> sel.fit_transform(X)
array([[0, 1],
       [1, 0],
       [0, 0],
       [1, 1],
       [1, 0],
       [1, 1]])
```

```python
>>> from sklearn.datasets import load_iris
>>> from sklearn.feature_selection import SelectKBest
>>> from sklearn.feature_selection import f_classif
>>> X, y = load_iris(return_X_y=True)
>>> X.shape
(150, 4)
>>> X_new = SelectKBest(f_classif, k=2).fit_transform(X, y)
>>> X_new.shape
(150, 2)
```

```python
>>> from sklearn.svm import LinearSVC
>>> from sklearn.datasets import load_iris
>>> from sklearn.feature_selection import SelectFromModel
>>> X, y = load_iris(return_X_y=True)
>>> X.shape
(150, 4)
>>> lsvc = LinearSVC(C=0.01, penalty="l1", dual=False).fit(X, y)
>>> model = SelectFromModel(lsvc, prefit=True)
>>> X_new = model.transform(X)
>>> X_new.shape
(150, 3)
```

> Kaynak: [Feature selection](https://scikit-learn.org/stable/modules/feature_selection.html) — scikit-learn 1.10 User Guide, §1.13.1 (filter: variance), §1.13.2 (univariate filter), §1.13.4.1 (L1-based, embedded). Wrapper tarafı için aynı sayfada `RFE` (§1.13.3) ve `SequentialFeatureSelector` (§1.13.5, forward/backward) var.

#### Feature Subset Assessment

Evaluate different subsets of features and select the one that provides the best model performance. The dataset is divided into three sets:

- **Training Set:** Used to train the model on different feature subsets.
- **Validation Set:** Used to evaluate which feature subset performs best. Often cross-validation is applied to reduce variance.
- **Test Set:** The final feature subset is tested on unseen data to assess the model's performance.

This is crucial for preventing overfitting, as it ensures that the selected features generalize to new data (test set seçim sürecine hiç karışmamalı).

#### Examples of Feature Selection Algorithms

| | Univariate | Multivariate |
|---|---|---|
| **Linear** | T-test, AUC, feature ranking | RFE with linear SVM or LDA |
| **Non-linear** | Mutual information feature ranking | Nearest Neighbors, Neural Nets, Trees, SVM |

- **Univariate methods** rank features individually (e.g., T-test, AUC).
- **Multivariate methods** evaluate multiple features simultaneously (e.g., RFE with a linear SVM).
- **Linear vs non-linear:** linear methods assume linear relationships, non-linear ones (mutual information, nearest neighbors) can capture more complex interactions.

![Feature selection algorithms by complexity](../../../ML/fig/image40.png)

### Generalization Error

The generalization error (or true error) refers to how well a model performs on unseen, real-world data. A model might perform exceptionally well on the training set, but this is not always an indication of its performance on the test set.

### Misclassification Rate and Confusion Matrix

The misclassification rate measures how often the predicted label does not match the actual label ($I(\cdot)$ = indicator function):

$$
\text{Error} = \frac{1}{n}\sum_{i=1}^{n} I(y_i \neq \hat{y}_i)
$$

#### Confusion Matrix

![Confusion matrix example](../../../ML/fig/image42.png)

A confusion matrix breaks down the predictions into four categories:

- **True Positives (TP):** Correctly classified positive samples.
- **True Negatives (TN):** Correctly classified negative samples.
- **False Positives (FP):** Negative samples incorrectly classified as positive (**Type I error**).
- **False Negatives (FN):** Positive samples incorrectly classified as negative (**Type II error**).

For example, FN is much worse in health care: if you cannot identify cancer, it will get worse in a couple of years. The confusion matrix helps us understand where the model is making mistakes and whether it tends to overpredict one class.

#### Precision and Recall

$$
\text{Precision} = \frac{TP}{TP+FP}, \qquad \text{Recall (Sensitivity, TPR)} = \frac{TP}{TP+FN}, \qquad \text{Specificity} = \frac{TN}{TN+FP}
$$

- **Recall (Sensitivity):** The proportion of true positives out of all actual positives — how well the model finds positive cases.
- **Precision (Positive Predictive Value):** The proportion of true positives out of all predicted positives — how often the model is correct when it predicts positive.
- These metrics are crucial for imbalanced datasets, where accuracy alone can be misleading.

#### F1 Score

The F1 score is the harmonic mean of precision and recall, useful when the data is imbalanced:

$$
F_1 = 2\times\frac{\text{Precision}\times\text{Recall}}{\text{Precision}+\text{Recall}}
$$

- F1 is symmetric in precision and recall (weights them equally), but it is **not symmetric with respect to the classes**: it depends on which class is labeled positive and ignores TN.
- A low F1 score indicates that the model is not handling the positive class well (too many FPs or FNs). This may require adjusting the model, choosing better features, or retraining with better data.

#### Multi-Class Classification Metrics

Example: computer vision — digit classification.

- **Multi-class confusion matrix:** extended to an $N\times N$ matrix, where $N$ is the number of classes.
- **Accuracy:** the sum of the diagonal elements (correctly classified samples) divided by the total number of samples.
- **Precision and F1 per class:** computed for each class independently by treating that class as positive and the rest as negative ("Class-A vs not Class-A"); then averaged (macro / weighted).

```python
>>> from sklearn.metrics import confusion_matrix
>>> y_true = [2, 0, 2, 2, 0, 1]
>>> y_pred = [0, 0, 2, 2, 0, 2]
>>> confusion_matrix(y_true, y_pred)
array([[2, 0, 0],
       [0, 0, 1],
       [1, 0, 2]])
```

```python
>>> y_true = [0, 0, 0, 1, 1, 1, 1, 1]
>>> y_pred = [0, 1, 0, 1, 0, 1, 0, 1]
>>> tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel().tolist()
>>> tn, fp, fn, tp
(2, 1, 2, 3)
```

```python
>>> from sklearn.metrics import classification_report
>>> y_true = [0, 1, 2, 2, 0]
>>> y_pred = [0, 0, 2, 1, 0]
>>> target_names = ['class 0', 'class 1', 'class 2']
>>> print(classification_report(y_true, y_pred, target_names=target_names))
              precision    recall  f1-score   support

     class 0       0.67      1.00      0.80         2
     class 1       0.00      0.00      0.00         1
     class 2       1.00      0.50      0.67         2

    accuracy                           0.60         5
   macro avg       0.56      0.50      0.49         5
weighted avg       0.67      0.60      0.59         5
```

> Kaynak: [Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html) — scikit-learn 1.10 User Guide, §Confusion matrix, §Classification report

### How About Continuous Scores?

The model can provide continuous scores (probabilities between 0 and 1) instead of hard labels; they represent how confident the model is about a class. We set a **threshold** to convert these scores into positive / negative predictions.

![Thresholds A, B, C on the class-probability axis and the resulting ROC points](../../../ML/fig/image46.png)

$$
TPR = \frac{TP}{P}, \qquad FPR = \frac{FP}{N}
$$

($P$ = number of actual positives, $N$ = number of actual negatives.) Örneğin threshold C'de (10 pozitif, 10 negatif): C'nin sağında 3 kırmızı (pozitif) nokta var, hiç mavi yok → $TPR = 3/10 = 0.3$, $FPR = 0/10 = 0$. (Figürde "= 0.5" yazıyor; $3/10$ aslında $0.3$'tür.) Threshold'u sola (B, A) kaydırdıkça hem TPR hem FPR artar ve ROC eğrisinin noktaları elde edilir.

Direkt olarak 0.5 threshold seçilebilir fakat bir dezavantajı, skorların (score'ların) taşıdığı bilgiyi kaybetmiş olmamız. O yüzden tüm aralıkları test edip en iyi threshold'u seçebilirsin.

### Area Under the Curve (ROC–AUC)

The ROC curve evaluates model performance across **all** possible thresholds:

- The Y-axis is the True Positive Rate (TPR); the X-axis is the False Positive Rate (FPR).
- **AUC (Area Under the Curve)** measures how well the model separates the classes. AUC = 0.76 means: if we pick a random positive and a random negative instance, the model gives the positive one a higher score 76% of the time.

![ROC curves: perfect, better, good and random classifiers](../../../ML/fig/image48.png)

- **Perfect Classifier:** TPR = 100% and FPR = 0%; the curve reaches the top-left corner, AUC = 1.
- **Good Classifier:** The curve lies between "random" and "perfect".
- **Random Classifier:** The curve lies along the diagonal ($y = x$), AUC = 0.5 — no predictive power.

```python
>>> import numpy as np
>>> from sklearn.metrics import roc_curve
>>> y = np.array([1, 1, 2, 2])
>>> scores = np.array([0.1, 0.4, 0.35, 0.8])
>>> fpr, tpr, thresholds = roc_curve(y, scores, pos_label=2)
>>> fpr
array([0. , 0. , 0.5, 0.5, 1. ])
>>> tpr
array([0. , 0.5, 0.5, 1. , 1. ])
>>> thresholds
array([ inf, 0.8 , 0.4 , 0.35, 0.1 ])
```

```python
>>> from sklearn.datasets import load_breast_cancer
>>> from sklearn.linear_model import LogisticRegression
>>> from sklearn.metrics import roc_auc_score
>>> X, y = load_breast_cancer(return_X_y=True)
>>> clf = LogisticRegression().fit(X, y)
>>> clf.classes_
array([0, 1])
>>> y_score = clf.predict_proba(X)[:, 1]
>>> roc_auc_score(y, y_score)
0.99
>>> roc_auc_score(y, clf.decision_function(X))
0.99
```

> Kaynak: [Metrics and scoring — Receiver operating characteristic (ROC)](https://scikit-learn.org/stable/modules/model_evaluation.html) — scikit-learn 1.10 User Guide

### Baseline Error

In real-world applications the distribution of positive and negative instances is often unbalanced. For example, in human vs bot detection or benign vs malignant tumor classification, there are many more negatives (human, benign) than positives (bot, malignant). A model that only predicts the majority class can achieve high accuracy, but this is misleading.

For instance, if 90% of instances are negative, a classifier that always predicts "negative" has 90% accuracy, even though it cannot distinguish the classes at all. Therefore, accuracy is not a reliable metric on imbalanced data, and a model should always be compared against a **Dummy Classifier** baseline — one that predicts the majority class, or predicts randomly according to the class distribution.

- Kendi notum: dummy classifier'ı şöyle düşün — $u \sim U(0,1)$ çek; $u > 0.9$ ise 1, değilse 0 de (yani %10 pozitif oranını taklit eden rastgele tahmin, sklearn'de `strategy="stratified"`).

```python
>>> from sklearn.datasets import load_iris
>>> from sklearn.model_selection import train_test_split
>>> X, y = load_iris(return_X_y=True)
>>> y[y != 1] = -1
>>> X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=0)

>>> from sklearn.dummy import DummyClassifier
>>> from sklearn.svm import SVC
>>> clf = SVC(kernel='linear', C=1).fit(X_train, y_train)
>>> clf.score(X_test, y_test)
0.63
>>> clf = DummyClassifier(strategy='most_frequent', random_state=0)
>>> clf.fit(X_train, y_train)
DummyClassifier(random_state=0, strategy='most_frequent')
>>> clf.score(X_test, y_test)
0.579

>>> clf = SVC(kernel='rbf', C=1).fit(X_train, y_train)
>>> clf.score(X_test, y_test)
0.94
```

> Kaynak: [Metrics and scoring — Dummy estimators](https://scikit-learn.org/stable/modules/model_evaluation.html) — scikit-learn 1.10 User Guide

### Train / Test / Validation Split

When building a model, the dataset is split into different sets to assess performance and avoid overfitting.

- **Training set:** Where the model learns the patterns in the data.
- **Validation set:** Used to tune hyperparameters and make decisions about the model (cross-validation uses rotating validation folds).
- **Test set:** Used only once, after the model has been fully trained and tuned, to evaluate its real-world performance.

In some cases only training and test sets are used; in others the dataset is split into three sets.

### Cross-Validation

![5-fold cross-validation](../../../ML/fig/image49.png)

Cross-validation evaluates model performance by splitting the dataset into $K$ folds ($K$ iterations). In each iteration, one fold is used as the validation set and the rest as the training set, until every fold has been used for validation once. The final score is the average:

$$
\text{Performance} = \frac{1}{K}\sum_{k=1}^{K}\text{Performance}_k
$$

This reduces the variance of the performance estimate and shows whether the model generalizes across different subsets of the data.

- **Problem:** Belki sadece 10 negatifimiz var ve hepsi ilk validation fold'a denk geldi; o zaman training fold'larda hiç negatif kalmaz.
- **Çözüm — Stratified K-Fold:** Her fold'u oluştururken sınıfları ayrı ayrı böl (negatifleri ayrı, pozitifleri ayrı), böylece her fold'da sınıf oranı tüm veridekiyle aynı kalır. Maliyeti normal K-fold ile aynıdır (yine $K$ kez eğitim).

```python
>>> from sklearn.model_selection import cross_val_score
>>> clf = svm.SVC(kernel='linear', C=1, random_state=42)
>>> scores = cross_val_score(clf, X, y, cv=5)
>>> scores
array([0.96, 1. , 0.96, 0.96, 1. ])
```

```python
>>> from sklearn.model_selection import StratifiedKFold, KFold
>>> import numpy as np
>>> X, y = np.ones((50, 1)), np.hstack(([0] * 45, [1] * 5))
>>> skf = StratifiedKFold(n_splits=3)
>>> for train, test in skf.split(X, y):
...     print('train -  {}   |   test -  {}'.format(
...         np.bincount(y[train]), np.bincount(y[test])))
train -  [30  3]   |   test -  [15  2]
train -  [30  3]   |   test -  [15  2]
train -  [30  4]   |   test -  [15  1]
>>> kf = KFold(n_splits=3)
>>> for train, test in kf.split(X, y):
...     print('train -  {}   |   test -  {}'.format(
...         np.bincount(y[train]), np.bincount(y[test])))
train -  [28  5]   |   test -  [17]
train -  [28  5]   |   test -  [17]
train -  [34]   |   test -  [11  5]
```

> Kaynak: [Cross-validation: evaluating estimator performance](https://scikit-learn.org/stable/modules/cross_validation.html) — scikit-learn 1.10 User Guide (ilk blokta `X, y` iris ve `from sklearn import svm` önceden tanımlı). KFold çıktısında son fold'un tüm pozitifleri aldığına dikkat — tam yukarıdaki problem.

### Discriminative vs Generative Approaches

![Discriminative: directly estimate P(y|x); Generative: estimate P(x|y) to deduce P(y|x)](../../../ML/fig/image50.png)

- **Generative** modeling: we learn the class-conditional distributions $P(\mathbf{x}\mid y=\text{blue})$ and $P(\mathbf{x}\mid y=\text{red})$ (and priors), then use Bayes' rule to compare $P(y\mid\mathbf{x})$ for a new point (ör. Naive Bayes, Week 6).
- **Discriminative** models like SVM or logistic regression find the boundary between the classes (or $P(y\mid\mathbf{x})$ directly) without modeling how the data points are distributed.

### Sık yapılan hatalar / sınav tuzakları

- Precision ≠ specificity. Precision $= TP/(TP+FP)$, specificity $= TN/(TN+FP)$.
- Recall = sensitivity = TPR; ROC'un x-ekseni $FPR = 1 - \text{specificity}$.
- Imbalanced veride %90 accuracy hiçbir şey ifade etmeyebilir — önce dummy baseline'a bak.
- Feature selection'ı tüm veri üzerinde yapıp sonra CV yapmak data leakage'dır; selection pipeline içinde, her fold'da ayrı yapılmalı.
- Correlation ≈ 0, bağımsızlık demek değildir (MI yüksek olabilir).
- Test set'e bakarak threshold / hyperparameter seçme.

### Endüstride

- Text: `sklearn.feature_extraction.text`, `gensim`, Hugging Face `transformers` (BERT embeddings), `spaCy` (lemmatization, POS).
- Görüntü: OpenCV (`cv2.cornerHarris`, Haar cascade dosyaları), torchvision pretrained CNN'ler feature extractor olarak.
- Graph: NetworkX; büyük graph'larda igraph / graph-tool, node embedding için node2vec.
- Model değerlendirme: `sklearn.metrics`, `Pipeline` + `cross_val_score` / `GridSearchCV`; imbalanced veri için PR-AUC ve `class_weight`.

### Kaynaklar

- Salton, G., Wong, A., Yang, C. S. (1975). A vector space model for automatic indexing. *Communications of the ACM*, 18(11). [DOI 10.1145/361219.361220](https://doi.org/10.1145/361219.361220)
- Mikolov, T. et al. (2013). Efficient Estimation of Word Representations in Vector Space. [arXiv:1301.3781](https://arxiv.org/abs/1301.3781)
- Pennington, J., Socher, R., Manning, C. (2014). GloVe: Global Vectors for Word Representation. *EMNLP*. [ACL Anthology D14-1162](https://aclanthology.org/D14-1162/)
- Devlin, J. et al. (2019). BERT. *NAACL*. [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)
- Harris, C., Stephens, M. (1988). A combined corner and edge detector. *Alvey Vision Conference*.
- Viola, P., Jones, M. (2001). Rapid object detection using a boosted cascade of simple features. *CVPR*. [DOI 10.1109/CVPR.2001.990517](https://doi.org/10.1109/CVPR.2001.990517)
- Tibshirani, R. (1996). Regression Shrinkage and Selection via the Lasso. *JRSS-B*, 58(1).
- Guyon, I., Elisseeff, A. (2003). An Introduction to Variable and Feature Selection. *JMLR* 3. [JMLR](https://www.jmlr.org/papers/v3/guyon03a.html)
- Fawcett, T. (2006). An introduction to ROC analysis. *Pattern Recognition Letters*, 27(8). [DOI 10.1016/j.patrec.2005.10.010](https://doi.org/10.1016/j.patrec.2005.10.010)
- Barabási, A.-L. (2016). *Network Science*, Bölüm 2. [Açık erişim](http://networksciencebook.com/)
- Hastie, Tibshirani, Friedman — *ESL*, §7.10 (cross-validation). [Açık erişim](https://hastie.su.domains/ElemStatLearn/)
