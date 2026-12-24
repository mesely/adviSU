---
course: ML
course_title: "Machine Learning (CS 412)"
title: "Week 4 — k-Nearest Neighbors (kNN)"
language: tr
source: ML/04_week4_knn.md
covers:
  - "kNN algoritması: sezgi ve formal tanım (classification ve regression)"
  - "Decision boundary ve $k$'nın etkisi; training / test error vs $k$"
  - "Distance measures ve metric özellikleri; feature normalization (Standard, MinMax, Robust, Normalizer)"
  - "Tiebreaker, distance-weighted voting, kNN regression, interpolation vs extrapolation"
  - "Özet: artılar / eksiler ve hesaplama maliyeti"
sections:
  - {line: 39, title: "The Idea"}
  - {line: 51, title: "Formal Definition"}
  - {line: 75, title: "Decision Boundary"}
  - {line: 94, title: "Error Rates and $k$"}
  - {line: 104, title: "Choosing $k$"}
  - {line: 126, title: "Distance Measures"}
  - {line: 139, title: "Feature Normalization"}
  - {line: 156, title: "Putting All Parts of kNN Together"}
  - {line: 203, title: "Can We Use kNN for Regression?"}
  - {line: 247, title: "In Summary"}
  - {line: 261, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 269, title: "Endüstride"}
  - {line: 275, title: "Kaynaklar"}
---

## Week 4 — k-Nearest Neighbors (kNN)

**Bu bölümde:**

- kNN algoritması: sezgi ve formal tanım (classification ve regression)
- Decision boundary ve $k$'nın etkisi; training / test error vs $k$
- Distance measures ve metric özellikleri; feature normalization (Standard, MinMax, Robust, Normalizer)
- Tiebreaker, distance-weighted voting, kNN regression, interpolation vs extrapolation
- Özet: artılar / eksiler ve hesaplama maliyeti

### The Idea

kNN predicts the class of a new item based on its surrounding neighbors. We have a bunch of labeled items, and based on these, we predict which class a new item belongs to.

1. Measure the distance between the new item $P$ and the other labeled examples (Class A, Class B, Class C).
2. Choose the $k$ items with the smallest distance.
3. Let the closest neighbors define the class of the new item $P$ (majority vote).

Example: If $P$'s 6 closest neighbors are 3 from Class A, 2 from Class B and 1 from Class C, $P$ is assigned to Class A.

![New point P and its nearest neighbors from classes A, B, C](../../../ML/fig/image70.png)

### Formal Definition

Given training data $D=\{(\mathbf{x}_1,y_1),\dots,(\mathbf{x}_N,y_N)\}$ and a test sample $\mathbf{x}$:

- Find the $k$ most similar training examples to $\mathbf{x}$ (its neighborhood $N_k(\mathbf{x})$).
- **Classification:** choose the majority label among those neighbors:

$$
\hat{y} = \arg\max_{c}\sum_{i\in N_k(\mathbf{x})} \mathbb{1}(y_i = c)
$$

- **Regression:** choose the average target among those neighbors:

$$
\hat{y} = \frac{1}{k}\sum_{i\in N_k(\mathbf{x})} y_i
$$

- The algorithm requires the hyper-parameter $k$ and a distance function to compute similarities between $\mathbf{x}$ and the training samples. There is no real "training" step: kNN is a **lazy / instance-based** learner.

**Two issues in kNN:**

1. **How to calculate distance.** We learned various ways to compute closeness between items, such as Euclidean (L2-norm), cosine similarity, Hamming distance, etc. Some are more suitable for specific situations.
2. **Choosing the value of $k$.** It must be selected carefully, as it directly affects the results. It is a hyper-parameter defined beforehand; typically you start with a default value where $k < N$ (ve binary problemde tie olmasın diye tek sayı).

### Decision Boundary

The decision boundary is formed by the points that are equidistant from class 1 and class 0 training points. On one side all points are classified as 1, on the other side as 0. For 1-NN the boundary is made of pieces of perpendicular bisectors between neighboring points of different classes (Voronoi diagram). The red segments in the figure illustrate such equal distances in the feature space ($X_1$, $X_2$).

![1-NN decision boundary](../../../ML/fig/image71.png)

![Decision boundaries for k = 1, 3, 5, 7](../../../ML/fig/image72.png)

- **$k = 1$:** The model places heavy emphasis on individual data points, giving very detailed but jagged boundaries. The model tends to overfit, trying to classify every training point perfectly, which may hurt test performance.
- **$k = 3$:** The boundaries become a bit smoother. Overfitting is reduced, but the model still remains relatively complex.
- **$k = 5$:** The boundaries smooth out further; as more neighbors are considered, generalization improves.
- **$k = 7$:** The smoothest and simplest boundaries. The model classifies more generally without focusing on individual points — in this example the best balance between training and test performance.

![ESL'in iki sınıflı simülasyon verisinde 15-nearest-neighbor sınıflandırıcısının karar sınırı.](../../../ML/fig/book_esl_fig2_2.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 2.2 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figürde $k = 15$: turuncu ve mavi bölgeler 15 komşunun majority vote'uyla belirleniyor. Sınır $k=1$'e göre çok daha düzgün, ama yine de lineer bir sınırdan çok daha esnek. Kitabın Figure 2.3'ü aynı veride 1-NN'i gösterir; orada her training noktası doğru sınıflanır (training error = 0) ve sınır parça parça adacıklara dönüşür.

### Error Rates and $k$

![Predictive error on training and test data vs k](../../../ML/fig/image73.png)

- When $k = 1$, the **training error is zero** because each training point is its own nearest neighbor — the model memorizes the training data (overfitting), which leads to poor test performance.
- **Training error increases** as $k$ increases, because the model becomes smoother/simpler and stops memorizing every point.
- **Test error** first decreases as $k$ increases, since the model moves away from memorization and generalizes better. But if $k$ becomes too large, the test error rises again as the model becomes too simplistic and fails to capture the class distinctions.

In conclusion, the optimal $k$ is where the **test (validation) error is minimized** — the model generalizes well without overfitting or underfitting.

### Choosing $k$

- **Small $k$:** Many small regions for each class → non-smooth boundaries and overfitting (low bias, high variance).
- **Large $k$:** Fewer, larger regions → smoother boundaries. If $k$ is too large, underfitting (high bias); in the extreme $k=N$, every point gets the majority class.
- **Choosing $k$:** Often data-dependent and heuristic. A common approach is cross-validation: hold out part of the training data to find the best $k$.

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_iris(return_X_y=True)
pipe = make_pipeline(StandardScaler(), KNeighborsClassifier())
grid = GridSearchCV(pipe, {"kneighborsclassifier__n_neighbors": [1, 3, 5, 7, 9, 15]}, cv=5)
grid.fit(X, y)
print(grid.best_params_, grid.best_score_)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (API: `GridSearchCV`, `make_pipeline`, `KNeighborsClassifier`).

### Distance Measures

An important component of kNN is the similarity / distance measure. It defines which items are close to each other: it maps two vectors to a single non-negative number representing their distance.

Some distance measures do not satisfy all the conditions to be a **distance metric**. A proper metric satisfies:

- $d(\mathbf{x},\mathbf{y}) \geq 0$ (non-negativity)
- $d(\mathbf{x},\mathbf{y}) = 0 \iff \mathbf{x} = \mathbf{y}$ (identity)
- $d(\mathbf{x},\mathbf{y}) = d(\mathbf{y},\mathbf{x})$ (symmetry)
- $d(\mathbf{x},\mathbf{y}) \leq d(\mathbf{x},\mathbf{z}) + d(\mathbf{z},\mathbf{y})$ (triangle inequality): the direct distance between two points is never longer than going through a third point.

Cosine-based distance ($1-\cos$) does not satisfy all of these (e.g., the triangle inequality, and $d=0$ for any two vectors pointing in the same direction), whereas Euclidean distance does. However, the downside of Euclidean distance is that features with very large values dominate it, which makes normalization important.

### Feature Normalization

![Distance dominated by the large-scale feature vs after scaling](../../../ML/fig/image74.png)

- **Left:** Two features $x_1$ and $x_2$ on different scales: if $x_1$ has very large values and $x_2$ very small ones, the distance between two points is dominated by $x_1$, which can mislead the predictions (en yakın komşu sadece $x_1$'e göre belirlenir).
- **Right:** After scaling, both features contribute comparably to the distance, giving a fairer distance measurement and better model performance. (Figürde $x_1$ ekseni $\alpha x_1$ ile ölçeklenince en yakın komşu değişiyor.)

![Original data vs StandardScaler, MinMaxScaler, RobustScaler, Normalizer](../../../ML/fig/image75.png)

The figure shows the effect of different normalization methods (bkz. Week 1 kod örnekleri):

- **Original data:** Not normalized. The horizontal feature ranges roughly from 0 to 15, the vertical from −5 to 10 — this discrepancy hurts distance-based algorithms.
- **StandardScaler:** Subtracts the mean $\mu$ and divides by the standard deviation $\sigma$: $s = \frac{x-\mu}{\sigma}$. Each feature gets zero mean and unit variance.
- **MinMaxScaler:** Uses each feature's minimum and maximum: $s = \frac{x-x_{\min}}{x_{\max}-x_{\min}}$, scaling into $[0,1]$.
- **RobustScaler:** Uses the median and the interquartile range (IQR): $s = \frac{x-\text{median}}{\text{IQR}}$, so it is less sensitive to outliers.
- **Normalizer:** Scales each **data point (row)** to unit norm, preserving its direction; suitable for direction-based measures like cosine similarity.

### Putting All Parts of kNN Together

1. **Distance calculation:** Compute the distance between the test instance and every training instance (Euclidean or another metric), after normalizing the features.
2. **Select the nearest $k$ instances.**
3. **Assign a label:** Majority vote among the $k$ neighbors.
4. **Tiebreaker:** If $k$ is even and the classes are tied (e.g., $k=2$ with one neighbor from each class), distances become important: drop the farther one and give priority to the closer instance (or reduce $k$ by one).
5. **Weighted voting by distance:** Instead of equal votes, weight each neighbor by its distance, e.g. $w_i = \frac{1}{d(\mathbf{x},\mathbf{x}_i)^2}$, so closer neighbors have more influence.

```python
>>> X = [[0], [1], [2], [3]]
>>> y = [0, 0, 1, 1]
>>> from sklearn.neighbors import KNeighborsClassifier
>>> neigh = KNeighborsClassifier(n_neighbors=3)
>>> neigh.fit(X, y)
KNeighborsClassifier(...)
>>> print(neigh.predict([[1.1]]))
[0]
>>> print(neigh.predict_proba([[0.9]]))
[[0.666 0.333]]
```

> Kaynak: [KNeighborsClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsClassifier.html) — scikit-learn 1.10 API, Examples. User Guide'a göre varsayılan `weights='uniform'` (çoğunluk oyu); `weights='distance'` komşuları uzaklığın tersiyle ağırlıklandırır ([Nearest Neighbors](https://scikit-learn.org/stable/modules/neighbors.html)).

```python
>>> from sklearn.neighbors import NearestNeighbors
>>> import numpy as np
>>> X = np.array([[-1, -1], [-2, -1], [-3, -2], [1, 1], [2, 1], [3, 2]])
>>> nbrs = NearestNeighbors(n_neighbors=2, algorithm='ball_tree').fit(X)
>>> distances, indices = nbrs.kneighbors(X)
>>> indices
array([[0, 1],
       [1, 0],
       [2, 1],
       [3, 4],
       [4, 3],
       [5, 4]]...)
>>> distances
array([[0.        , 1.        ],
       [0.        , 1.        ],
       [0.        , 1.41421356],
       [0.        , 1.        ],
       [0.        , 1.        ],
       [0.        , 1.41421356]])
```

> Kaynak: [Nearest Neighbors — Unsupervised Nearest Neighbors](https://scikit-learn.org/stable/modules/neighbors.html) — scikit-learn 1.10 User Guide

### Can We Use kNN for Regression?

![kNN regression with k = 1, 2, 3 at x = 4](../../../ML/fig/image76.png)

Yes. The main difference:

- In **classification**, the test instance gets the majority class of its $k$ nearest neighbors.
- In **regression**, the prediction is the **average** of the neighbors' target values.

**Worked example (tahtadaki tablo):** training points and their distances to the query $x = 4$:

| $x$ | $y$ | $\lvert x - 4\rvert$ |
|---|---|---|
| 1 | 4 | 3 |
| 1.5 | 6 | 2.5 |
| 3.2 | 6 | 0.8 |
| 5 | 3 | 1 |
| 5.8 | 2 | 1.8 |

- 1-NN: nearest is $x=3.2$ → $\hat{y} = 6$
- 2-NN: $x=3.2, 5$ → $\hat{y} = (6+3)/2 = 4.5$
- 3-NN: $x=3.2, 5, 5.8$ → $\hat{y} = (6+3+2)/3 \approx 3.67$

These are the red points in the figure.

**Interpolation and extrapolation:**

- **Interpolation:** Predicting within the range of the observed data (e.g., $x=4$, between 2 and 6 on the graph).
- **Extrapolation:** Predicting outside the observed range (e.g., $x = 0$ or beyond 6).
- kNN performs well for interpolation but is unreliable for extrapolation: outside the data range it can only repeat the values of the boundary points.

```python
>>> X = [[0], [1], [2], [3]]
>>> y = [0, 0, 1, 1]
>>> from sklearn.neighbors import KNeighborsRegressor
>>> neigh = KNeighborsRegressor(n_neighbors=2)
>>> neigh.fit(X, y)
KNeighborsRegressor(...)
>>> print(neigh.predict([[1.5]]))
[0.5]
```

> Kaynak: [KNeighborsRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsRegressor.html) — scikit-learn 1.10 API, Examples

### In Summary

- **Simple and intuitive:** Easily implementable.
- **Stores all training data in memory:** Even at test time, all the training data must be kept.
- **Expensive at test time:** Brute force costs $O(ND)$ per test point ($N$: number of training points, $D$: dimensionality). KD-tree / ball-tree yapıları düşük boyutta bunu hızlandırır.
- **Sensitive to noisy / irrelevant features:** They distort the distances and harm performance (feature selection ve scaling önemli).
- **May perform poorly in high dimensions:** Curse of dimensionality — distances become less meaningful as all points become roughly equidistant.

![Birim küpte, verinin belli bir oranını yakalayan alt küpün kenar uzunluğu; farklı boyut sayıları p için.](../../../ML/fig/book_esl_fig2_6.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 2.6 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figürün sağ panelinde: verinin %10'unu komşuluk olarak yakalamak için $p = 1$'de eksenin %10'unu kapsamak yeter, ama $p = 10$'da her koordinatın ~%80'ini kapsamak gerekir ($0.1^{1/10} \approx 0.8$). Yani yüksek boyutta "en yakın komşular" aslında yakın değildir; kNN'in local olma varsayımı çöker.

### Sık yapılan hatalar / sınav tuzakları

- $k=1$'de training error **sıfırdır**; training error $k$ arttıkça **artar** (azalmaz).
- Scaling yapmadan Euclidean kullanmak.
- Binary sınıflamada çift $k$ seçip tie'ı düşünmemek.
- kNN'in "training" maliyeti yok, maliyet **test zamanında**.
- Cosine similarity'yi "metric" sanmak.

### Endüstride

- `sklearn.neighbors` (`KNeighborsClassifier`, `KNeighborsRegressor`, `NearestNeighbors`; `algorithm='ball_tree'|'kd_tree'|'brute'`).
- Büyük ölçekte approximate nearest neighbor: FAISS, Annoy, HNSW (hnswlib), vektör veritabanları (pgvector, Milvus) — recommendation, semantic search, RAG retrieval.
- Imputation: `sklearn.impute.KNNImputer`.

### Kaynaklar

- Cover, T., Hart, P. (1967). Nearest neighbor pattern classification. *IEEE Trans. Information Theory*, 13(1). [DOI 10.1109/TIT.1967.1053964](https://doi.org/10.1109/TIT.1967.1053964)
- Hastie, Tibshirani, Friedman — *ESL*, §2.3.2, §2.5 (curse of dimensionality) ve Bölüm 13 (prototype methods and nearest neighbors). [Açık erişim](https://hastie.su.domains/ElemStatLearn/)
- Mitchell, T. M. (1997). *Machine Learning*, Bölüm 8 (Instance-Based Learning). [Kitap sayfası](https://www.cs.cmu.edu/~tom/mlbook.html)
- scikit-learn User Guide: [Nearest Neighbors](https://scikit-learn.org/stable/modules/neighbors.html), [Preprocessing data](https://scikit-learn.org/stable/modules/preprocessing.html)
