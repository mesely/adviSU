---
course: ML
course_title: "Machine Learning (CS 412)"
title: "Week 3 — Decision Trees and Ensemble Learning"
language: tr
source: ML/03_week3_decision_tree.md
covers:
  - "Decision tree problem setting, axis-parallel decision boundaries, top-down induction (ID3)"
  - "Huffman coding sezgisi → entropy, conditional entropy, mutual information / information gain"
  - "Regression trees, overfitting, reduced-error pruning, artıları / eksileri"
  - "Ensemble learning: bias–variance trade-off, averaging, bagging, boosting (AdaBoost), Random Forest"
sections:
  - {line: 42, title: "Decision Tree"}
  - {line: 53, title: "Problem Setting"}
  - {line: 67, title: "Basic Algorithm for Top-Down Induction of Decision Trees (ID3)"}
  - {line: 89, title: "Huffman Code Example (entropy sezgisi)"}
  - {line: 116, title: "Entropy"}
  - {line: 133, title: "Conditional Entropy"}
  - {line: 143, title: "Mutual Information (Information Gain)"}
  - {line: 155, title: "Calculating Information Gain"}
  - {line: 175, title: "Which Attribute is the Best Classifier?"}
  - {line: 224, title: "Decision Regression Trees"}
  - {line: 255, title: "Overfitting Decision Trees"}
  - {line: 283, title: "Pros & Cons of Decision Trees"}
  - {line: 296, title: "Ensemble Learning"}
  - {line: 312, title: "Bias vs Variance Trade-Off"}
  - {line: 401, title: "Random Forests Algorithm"}
  - {line: 457, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 466, title: "Endüstride"}
  - {line: 472, title: "Kaynaklar"}
---

## Week 3 — Decision Trees and Ensemble Learning

**Bu bölümde:**

- Decision tree problem setting, axis-parallel decision boundaries, top-down induction (ID3)
- Huffman coding sezgisi → entropy, conditional entropy, mutual information / information gain
- Regression trees, overfitting, reduced-error pruning, artıları / eksileri
- Ensemble learning: bias–variance trade-off, averaging, bagging, boosting (AdaBoost), Random Forest

### Decision Tree

A decision tree is an algorithm that classifies data by splitting it at nodes based on features. At each node, the feature that provides the best split is selected, and the data is divided accordingly. This continues until the leaves are reached, which represent the classification result.

![Mammal classification tree (left) and PlayTennis tree with its data (right)](../../../ML/fig/image51.png)

- **Mammal example:** For warm-blooded animals, the next question is whether they give birth. If yes (and four-legged), they are mammals; if no, they are non-mammals. Cold-blooded animals are directly classified as "non-mammals". Body temperature is the best feature for the first split because cold-blooded animals are always non-mammals.
- **PlayTennis example:** The data is first split on **Outlook** (sunny, overcast, rain); then **Humidity** (under sunny) and **Wind** (under rain) are queried for further splits.

These attributes improve the classification, showing how the tree progressively splits on the most informative features.

### Problem Setting

Decision trees divide the feature space into **axis-parallel (hyper-)rectangles**. Continuous and multidimensional data is separated piece-wise, and each region is assigned a label.

- **Instance space $X$:** Each instance $\mathbf{x}\in X$ is a feature vector, e.g. `<Humidity=low, Wind=weak, Outlook=rain, Temp=hot>`.
- **Target function $f: X\rightarrow Y$:** The unknown function mapping a feature vector to a class. $Y$ is discrete (specific categories).
- **Hypothesis set $H$:** Each hypothesis $h$ is a decision tree. $h$ sorts $\mathbf{x}$ down the branches until it reaches a leaf, which provides the classification.

![Axis-parallel decision boundary and the corresponding tree](../../../ML/fig/image52.png)

- The boundary is not a single line but a **piece-wise** boundary, formed step by step by the splits.
- Decision trees do not create one linear separation in the continuous feature space; they progressively divide the space into discrete regions.
- Each split occurs in an axis-parallel manner (ör. $x_2 < 3$, sonra $x_1 < 4$), resulting in rectangular decision regions.

### Basic Algorithm for Top-Down Induction of Decision Trees (ID3)

1. Select an attribute $A$ as the "best" attribute for splitting the current node.
2. For each value (or condition) of $A$, create a new descendant node.
3. Sort the training examples to the leaf nodes.
4. If the training examples are perfectly classified, stop. Otherwise, recurse over the new leaf nodes.

**Methods for choosing the best attribute:**

- **Random:** Select any attribute at random.
- **Least-Values:** Choose the attribute with the smallest number of possible values.
- **Most-Values:** Choose the attribute with the largest number of possible values.
- **Max-Gain (Information Gain):** Choose the attribute with the largest expected information gain, i.e., the attribute that results in the smallest expected size of the subtrees rooted at its children.

The **ID3** algorithm (Quinlan, 1986) uses information gain to select the best attribute.

![ID3 paper'ındaki basit karar ağacı: kökte outlook, altında humidity ve windy; yapraklar P/N sınıfları.](../../../ML/fig/paper_quinlan1986_fig2.png)

> Figür: Quinlan (1986), *Induction of Decision Trees*, Machine Learning 1, Figure 2 — [Springer açık PDF](https://link.springer.com/content/pdf/10.1007/BF00116251.pdf)

Figür, ID3'ün orijinal "Saturday morning" hava durumu örneğinden (Mitchell'in PlayTennis örneği bu veriden gelir) üretilen ağaç: önce information gain'i en yüksek olan outlook seçiliyor, overcast dalı tek başına saf (P), sunny dalı humidity ile, rain dalı windy ile bölünüyor. Yukarıdaki 4 adımlı top-down algoritmanın çıktısı tam olarak böyle bir ağaçtır.

### Huffman Code Example (entropy sezgisi)

Every character in the ASCII table is represented with a fixed length of 8 bits. However, characters in a message are not used with the same frequency (e.g., "e" or "a" appear more often). Huffman coding represents more frequent characters with shorter bit sequences, improving compression.

With ASCII, a 7-character message needs $7\times 8 = 56$ bits. If we know some letters are used more often, we can give them fewer bits — this is the core of Huffman coding.

**How Huffman coding works** — character frequencies in our example:

| Character | $P(x_i)$ | Huffman code | Bit length $x_i$ |
|---|---|---|---|
| A | 0.125 | 000 | 3 |
| B | 0.125 | 001 | 3 |
| C | 0.25 | 01 | 2 |
| D | 0.5 | 1 | 1 |

D is the most frequent, so it gets the shortest code; A and B, being least frequent, get the longest; C is in between.

![Huffman tree](../../../ML/fig/image54.png)

**Average message length** ($x_i$ = bit length, $P(x_i)$ = probability of each character):

$$
E[X] = \sum_i x_i\,P(x_i) = 3(0.125) + 3(0.125) + 2(0.25) + 1(0.5) = 1.75 \text{ bits}
$$

**Efficiency:** a 7-character message takes $7\cdot 8 = 56$ bits in ASCII, but on average only $7\cdot 1.75 = 12.25$ bits with Huffman coding. Bu 1.75 değeri tam olarak bu dağılımın entropy'sidir — Huffman, olasılıklar $2^{-k}$ biçiminde olduğunda entropy sınırına ulaşır.

### Entropy

Entropy is a measure of uncertainty or randomness: the unpredictability of a random variable. For a random variable $Y$ with $k$ distinct values:

$$
H(Y) = -\sum_{i=1}^{k} P(Y=y_i)\log_2 P(Y=y_i)
$$

Each value's probability is multiplied by the logarithm of its (inverse) probability — the "ideal code length" of that value. The higher the entropy, the more uncertain the outcome; if all outcomes are equally likely, entropy is maximized ($\log_2 k$).

**Intuition:**

- Fair die (6 sides), $P(Y=y_i) = 1/6$: $H(Y) = -\log_2(1/6) = \log_2 6 \approx 2.585$ bits.
- Fair coin: $H(Y) = -\big(\tfrac12\log_2\tfrac12 + \tfrac12\log_2\tfrac12\big) = 1$ bit. Flipping a fair coin has an entropy of 1 bit; a biased coin has less.

![Entropy of a coin vs P(heads): more uncertainty, more entropy](../../../ML/fig/image56.png)

### Conditional Entropy

Conditional entropy measures the uncertainty remaining in $X$ when we already know $Y$. For a specific value $Y=v$:

$$
H(X\mid Y=v) = -\sum_{i=1}^{n} P(X=i\mid Y=v)\log_2 P(X=i\mid Y=v)
$$

and averaged over the values of $Y$: $H(X\mid Y) = \sum_{v} P(Y=v)\,H(X\mid Y=v)$.

### Mutual Information (Information Gain)

Mutual information, also known as information gain, measures how much information one variable contains about another:

$$
I(X;Y) = H(X) - H(X\mid Y) = H(Y) - H(Y\mid X)
$$

In decision trees, information gain is used to choose the best attribute: if knowing the value of an attribute significantly reduces the entropy of the target, the attribute provides a lot of information about the target.

**Practical example (soru):** What is the entropy of students enrolling in CS412 Machine Learning, given that the student is already registered in computer science? (Koşullu entropy sorusu: CS öğrencileri arasında kayıt olma oranı yüksekse $H(\text{enroll}\mid\text{CS})$ düşük olur.)

### Calculating Information Gain

$$
\text{Information Gain} = \text{entropy(parent)} - [\text{weighted average entropy(children)}]
$$

Example: a feature splits the data — the right side is $P(x\mid A > \text{threshold})$, the left side $P(x\mid A < \text{threshold})$. We compute the entropy for the parent and for the children:

![Parent (30 instances) split into 17 and 13 instances](../../../ML/fig/image60.png)

$$
\begin{aligned}
H(\text{parent}) &= -\tfrac{14}{30}\log_2\tfrac{14}{30} - \tfrac{16}{30}\log_2\tfrac{16}{30} = 0.996\\
H(\text{child}_1) &= -\tfrac{13}{17}\log_2\tfrac{13}{17} - \tfrac{4}{17}\log_2\tfrac{4}{17} = 0.787\\
H(\text{child}_2) &= -\tfrac{1}{13}\log_2\tfrac{1}{13} - \tfrac{12}{13}\log_2\tfrac{12}{13} = 0.391\\
\text{weighted avg} &= \tfrac{17}{30}(0.787) + \tfrac{13}{30}(0.391) = 0.615\\
\text{IG} &= 0.996 - 0.615 = 0.38
\end{aligned}
$$

### Which Attribute is the Best Classifier?

![Gain(S, Humidity) = 0.151 vs Gain(S, Wind) = 0.048](../../../ML/fig/image62.png)

$$
\begin{aligned}
\text{Gain}(S,\text{Humidity}) &= 0.940 - \tfrac{7}{14}(0.985) - \tfrac{7}{14}(0.592) = 0.151\\
\text{Gain}(S,\text{Wind}) &= 0.940 - \tfrac{8}{14}(0.811) - \tfrac{6}{14}(1.0) = 0.048
\end{aligned}
$$

- Between these two, Humidity is the better split. (Tüm attribute'lara bakınca Mitchell'in örneğinde $\text{Gain}(S,\text{Outlook}) = 0.246$ en yüksektir, o yüzden root Outlook olur; Temperature $0.029$.)
- After the root, we continue splitting each impure branch with the remaining features until the branches are homogeneous (pure). Branches that are already pure (ör. Outlook = Overcast, hepsi Yes) become leaves.
- However, if we ask too many questions and create too many branches, the model overfits.

```python
>>> from sklearn.datasets import load_iris
>>> from sklearn.tree import DecisionTreeClassifier
>>> from sklearn.tree import export_text
>>> iris = load_iris()
>>> decision_tree = DecisionTreeClassifier(random_state=0, max_depth=2)
>>> decision_tree = decision_tree.fit(iris.data, iris.target)
>>> r = export_text(decision_tree, feature_names=iris['feature_names'])
>>> print(r)
|--- petal width (cm) <= 0.80
|   |--- class: 0
|--- petal width (cm) >  0.80
|   |--- petal width (cm) <= 1.75
|   |   |--- class: 1
|   |--- petal width (cm) >  1.75
|   |   |--- class: 2
```

```python
>>> from sklearn.datasets import load_iris
>>> from sklearn import tree
>>> iris = load_iris()
>>> X, y = iris.data, iris.target
>>> clf = tree.DecisionTreeClassifier()
>>> clf = clf.fit(X, y)
```

```python
>>> tree.plot_tree(clf)
[...]
```

> Kaynak: [Decision Trees](https://scikit-learn.org/stable/modules/tree.html) — scikit-learn 1.10 User Guide, §1.10.1 Classification. Not: `DecisionTreeClassifier(criterion="entropy")` information gain kullanır; varsayılan `"gini"`dir.

### Decision Regression Trees

We can also use decision trees for regression problems, but in this case we do not use information gain; the split criterion is the **mean squared error (variance reduction)**.

![Regression tree split sketch](../../../ML/fig/image63.png)

Kendi notum (tahtadaki el yazısı):

- $\bar{y}_1$: sol taraftaki hedef değerlerin ortalaması, $\bar{y}_2$: sağ taraftakilerin ortalaması (her yaprak kendi ortalamasını tahmin eder).
- Sonra her point için MSE hesaplıyorum; MSE'yi en çok düşüren split'i seçiyorum.
- Aynısını left ve right side için yapabildiğim kadar (recursive) yapıyorum.
- Overfit olmaması için depth hyperparameter'ı belirliyorum.

$$
\bar{y}_m = \frac{1}{n_m}\sum_{y\in Q_m} y, \qquad H(Q_m) = \frac{1}{n_m}\sum_{y\in Q_m}(y-\bar{y}_m)^2
$$

($Q_m$: node $m$'deki örnekler, $n_m$: sayıları; split, çocukların ağırlıklı $H$ toplamını minimize eder.)

```python
>>> from sklearn import tree
>>> X = [[0, 0], [2, 2]]
>>> y = [0.5, 2.5]
>>> clf = tree.DecisionTreeRegressor()
>>> clf = clf.fit(X, y)
>>> clf.predict([[1, 1]])
array([0.5])
```

> Kaynak: [Decision Trees — Regression / Mathematical formulation](https://scikit-learn.org/stable/modules/tree.html) — scikit-learn 1.10 User Guide

### Overfitting Decision Trees

- Overfitting occurs when the tree learns too much from the training data, branching too deeply; it becomes too specific to the training set and performs poorly on unseen data.
- It is indicated by a low error on the training set but a higher error on the test set.
- To prevent overfitting, we need to control the depth (complexity) of the tree. Two main strategies:
  - **Trial and error (early stopping):** Try different depths, evaluate on a validation set and stop growing the tree at the optimal depth.
  - **Pruning:** Grow the tree, then cut off branches that have little significance or contribute to overfitting. The key is to find a balance between a tree that is too simple (underfitting) and too complex (overfitting).

#### Reduced-Error Pruning

Reduced-error pruning simplifies the tree by removing nodes that do not improve accuracy on a validation set (Quinlan, 1987; Mitchell §3.7):

- Split the data into a training set and a validation set.
- **Pruning process:**
  - For each possible (internal) node, evaluate the impact of pruning it on the validation set. Pruning a node means replacing its subtree with a leaf that returns the majority class of the training examples at that node.
  - Greedily remove the node whose removal most improves validation accuracy.
  - Continue until further pruning harms validation performance.
- **Result:** The smallest, most accurate version of the tree (with respect to the validation set).
- **What if data is limited?** If the data is too limited for a separate validation set, use cross-validation or statistical approaches (e.g., C4.5'in pessimistic error / rule post-pruning).

Not: scikit-learn reduced-error pruning değil **minimal cost-complexity pruning** uygular (`ccp_alpha` parametresi).

![Spam verisinde ağaç boyutuna göre 10-fold CV hatası (mavi) ve test hatası (turuncu); üst eksende cost-complexity parametresi alpha.](../../../ML/fig/book_esl_fig9_4.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 9.4 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figürde ağaç birkaç yapraktan ~17 yaprağa kadar büyürken hata hızla düşüyor, sonra neredeyse düzleşiyor; ESL "one-standard-error" kuralıyla ~17 yapraklı ağacı seçiyor. Üst eksendeki $\alpha$, scikit-learn'deki `ccp_alpha`'nın karşılığı: $\alpha$ büyüdükçe ağaç daha çok budanır. Pruning seviyesini validation/CV ile seçmenin görsel hâli bu.

### Pros & Cons of Decision Trees

**Pros:**

1. **Interpretable, compact, and fast:** Trees are easy to understand and visualize; they break the data into simple decision rules.
2. **No need for feature normalization:** Unlike SVMs or neural networks, trees do not require scaling since splits are threshold rules on single features.
3. **Can work with missing data:** Some algorithms like C4.5 handle missing values.

**Cons:**

1. **Prone to overfitting:** Especially deep trees with many branches.
2. **Crude decision boundaries:** Piecewise, axis-aligned boundaries may be too simplistic for some problems (ör. diagonal bir sınırı ancak çok sayıda "basamak" ile yaklaşık temsil eder).

### Ensemble Learning

- Combines multiple models (usually weak models) to create a stronger model.
- Each model works on different parts of the data or uses different features.
- The final decision is made by aggregating the outputs (e.g., majority voting).
- Improves accuracy and robustness, as the combination reduces the individual weaknesses of each model.

#### Random Forest (özet)

- Random Forest is an ensemble of decision trees.
- Instead of relying on a single tree, it aggregates the results of many trees to make the final prediction.
- It selects random subsets of the training data (bootstrap) and of the features for each tree / split, reducing overfitting and increasing accuracy.
- Unlike a single tree's hard output, Random Forest can give probabilistic results by averaging the predictions across trees.

![Decision tree vs random forest decision boundaries on three datasets](../../../ML/fig/image65.png)

### Bias vs Variance Trade-Off

**Generalization error curve:** As model complexity increases, the generalization error (red curve) first decreases, but eventually increases again — too much complexity leads to overfitting.

![Bias–variance trade-off and the bullseye diagrams](../../../ML/fig/image66.png)

- **Bias:** Simple models have high bias (tend to underfit); as complexity increases, bias decreases.
- **Variance:** As complexity increases, variance rises: the model becomes overly sensitive to the particular training set and performs worse on unseen data (overfitting).
- **Optimal point:** Where bias and variance are balanced and the total error is minimal — the model is neither too simple nor too complex.
- **Bullseye diagrams** (red center = true value, blue dots = predictions from different training sets):
  - **Low bias, low variance (ideal):** Predictions are tightly grouped around the target.
  - **Low bias, high variance:** Predictions are centered on the target but spread out.
  - **High bias, low variance:** Predictions are consistently off-target in one direction.
  - **High bias, high variance:** Predictions are both scattered and far from the target.

**Error equation** (squared loss):

$$
\text{Err}(x) = \text{Bias}^2 + \text{Variance} + \text{Irreducible Error}
$$

As bias decreases, variance tends to increase and vice versa — the essence of the trade-off.

#### Averaging Reduces Variance

If a single model's prediction has variance $\text{Var}(X)$, averaging $N$ **independent** models gives:

$$
\text{Var}(\bar{X}) = \frac{\text{Var}(X)}{N}
$$

Averaging reduces variance because the errors of individual models cancel each other out. In practice models are correlated; with pairwise correlation $\rho$ the variance is $\rho\sigma^2 + \frac{1-\rho}{N}\sigma^2$ (ESL §15.2) — this is why Random Forest also de-correlates the trees with random feature subsets.

**Problem:** how can we get multiple independent models if we only have one training set? → **Bagging**.

#### Bagging (Bootstrap Aggregating)

Introduced by Leo Breiman (technical report 1994, published 1996), bagging takes repeated bootstrap samples from the training data and trains a model on each.

- **Bootstrap sampling:** Given a training set $D$ with $N$ examples, a new dataset $D'$ is created by drawing $N$ examples at random **with replacement** from $D$ (her bootstrap örneği orijinal noktaların ortalama ~%63.2'sini içerir).
- **Three steps:**
  1. Create multiple bootstrap datasets $D_1, D_2, \dots, D_k$.
  2. Train a classifier on each: $C_1, C_2, \dots, C_k$.
  3. Combine the predictions: average for regression, majority vote for classification.
- Bagging reduces model variance and stabilizes predictions.

![Tek ağacın test hatası (üstteki kesikli çizgi) ile bootstrap örnek sayısı arttıkça bagged trees'in test hatası; altta Bayes hatası.](../../../ML/fig/book_esl_fig8_10.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 8.10 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figürde orijinal tek ağacın test hatası ~0.45; birkaç düzine bootstrap ağacı ortalanınca hata ~0.36'ya iniyor ve orada sabitleniyor. Turuncu noktalar majority vote (consensus), yeşiller olasılıkların ortalaması. Variance azalıyor ama Bayes hatasına (0.20) inmiyor — bagging bias'ı düzeltmez.

#### Boosting

Boosting works **iteratively**. Unlike bagging, which trains classifiers independently, boosting trains each new classifier with more emphasis on the instances misclassified by the previous ones:

- A new classifier is trained, focusing on the data points that were misclassified before.
- The model thus learns to handle the difficult cases.
- Over time, the combination of classifiers reduces the overall error (özellikle bias'ı).

**AdaBoost (Adaptive Boosting; Freund & Schapire, 1997)** uses weighted instances. Initially all instances have equal weight. After each iteration:

- Instances misclassified by the current model get higher weights, so the next classifier pays more attention to them.
- In the boxes, the first model (Box 1) makes errors on some points; those are corrected by the next model (Box 2), and so on.
- In Box 4, the weighted combination of the weak learners gives a decision boundary that classifies more points correctly.

![AdaBoost: three weak learners combined into a strong one](../../../ML/fig/image68.png)

```python
>>> from sklearn.model_selection import cross_val_score
>>> from sklearn.datasets import load_iris
>>> from sklearn.ensemble import AdaBoostClassifier

>>> X, y = load_iris(return_X_y=True)
>>> clf = AdaBoostClassifier(n_estimators=100)
>>> scores = cross_val_score(clf, X, y, cv=5)
>>> scores.mean()
np.float64(0.95)
```

```python
>>> from sklearn.ensemble import BaggingClassifier
>>> from sklearn.neighbors import KNeighborsClassifier
>>> bagging = BaggingClassifier(KNeighborsClassifier(),
...                             max_samples=0.5, max_features=0.5)
```

> Kaynak: [Ensembles: Gradient boosting, random forests, bagging, voting, stacking](https://scikit-learn.org/stable/modules/ensemble.html) — scikit-learn 1.10 User Guide, §AdaBoost, §Bagging meta-estimator

### Random Forests Algorithm

![Bootstrap + random feature subsets → many trees → vote (bagging)](../../../ML/fig/image69.png)

Example: a credit score model. Our goal is to decide whether to approve or reject a person's credit application. The training set consists of many approved (positive) and rejected (negative) applications. The data is complex, and single trees may make wrong decisions — this is where Random Forest helps.

1. **Bootstrap sampling:** Each tree is trained on a bootstrap sample drawn with replacement from the original data. With 1000 data points, each tree is trained on 1000 points, but some appear multiple times and others not at all (bunlar o ağacın out-of-bag örnekleri olur).
2. **Random feature selection and growing trees:** At each node, only a random subset of $m$ features is considered for splitting (classification'da tipik olarak $m=\sqrt{d}$). This de-correlates the trees and prevents overfitting. In the credit model, features might include credit history, income, age, debt level, etc.; each split considers only a random subset of them.
3. **Combining trees:** Each tree classifies the new instance (approve / reject) and the forest takes the **majority vote**; for regression the prediction is the **average** of the trees.
   - Example: with 100 trees, 60 say "approve" and 40 say "reject" → the forest approves.

**Why does combining models work?** Different models perform better on different parts of the data: one model may misclassify certain points that another classifies correctly. In the credit example, one tree may weigh credit history too much and ignore income, rejecting a low-income customer with a good history; another tree focuses more on income and approves the same customer. Combining them balances out individual mistakes.

**Bias–variance view of ensembles:**

| Durum | Base model | Çözüm | Neden |
|---|---|---|---|
| Underfitting (high bias, low variance) | Weak learner (ör. stump) | **Boosting** | Sıralı düzeltme bias'ı azaltır |
| Overfitting (low bias, high variance) | Derin ağaç | **Bagging / Random Forest** | Ortalama variance'ı azaltır |

**Strengths and weaknesses:**

- **Strengths:** Random Forests typically don't require much tuning, are highly accurate, handle heterogeneous features well, and implicitly select important features (feature importances).
- **Weaknesses:** Less interpretable than a single tree, slower to train and predict, and don't work well with very high-dimensional sparse data (like text).

![Spam verisinde ağaç sayısına göre test hatası: bagging, random forest ve gradient boosting.](../../../ML/fig/book_esl_fig15_1.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 15.1 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figürde aynı spam verisinde random forest (mavi, ~%4.9 hata) bagging'den (turuncu, ~%5.4) daha iyi: random feature subset'leri ağaçları de-correlate ettiği için ortalama variance'ı daha çok düşürüyor. Gradient boosting (yeşil, ~%4.5) burada en iyisi. Ayrıca ağaç sayısı arttıkça RF ve bagging overfit etmiyor, eğri düzleşiyor.

```python
>>> from sklearn.model_selection import cross_val_score
>>> from sklearn.datasets import make_blobs
>>> from sklearn.ensemble import RandomForestClassifier
>>> from sklearn.ensemble import ExtraTreesClassifier
>>> from sklearn.tree import DecisionTreeClassifier

>>> X, y = make_blobs(n_samples=10000, n_features=10, centers=100,
...     random_state=0)

>>> clf = DecisionTreeClassifier(max_depth=None, min_samples_split=2,
...     random_state=0)
>>> scores = cross_val_score(clf, X, y, cv=5)
>>> scores.mean()
np.float64(0.98)

>>> clf = RandomForestClassifier(n_estimators=10, max_depth=None,
...     min_samples_split=2, random_state=0)
>>> scores = cross_val_score(clf, X, y, cv=5)
>>> scores.mean()
np.float64(0.999)
```

> Kaynak: [Ensembles — Random forests and other randomized tree ensembles](https://scikit-learn.org/stable/modules/ensemble.html) — scikit-learn 1.10 User Guide, §1.11.2.2 (ExtraTrees satırları kısaltıldı). Aynı sayfa: classification için iyi varsayılan `max_features="sqrt"`.

### Sık yapılan hatalar / sınav tuzakları

- Information gain hesaplarken çocuk entropy'lerini **örnek sayısıyla ağırlıklandırmayı** unutmak.
- Information gain çok değerli attribute'ları (ör. ID, tarih) kayırır; C4.5 bunu **gain ratio** ile düzeltir.
- Entropy'de $\log_2$ (bit) kullanılır; $0\log 0 = 0$ kabul edilir.
- Bagging variance'ı, boosting bias'ı azaltır — tersini söylemek klasik hata.
- $\text{Var}(\bar X)=\text{Var}(X)/N$ yalnızca **bağımsız** modeller için geçerli.
- Decision tree'ler scaling'e ihtiyaç duymaz; ama Random Forest feature importance'ları yüksek kardinaliteli feature'lara karşı yanlı olabilir.

### Endüstride

- `sklearn.tree`, `sklearn.ensemble` (RandomForest, ExtraTrees, AdaBoost, HistGradientBoosting).
- Tabular veride fiilî standart: gradient boosting kütüphaneleri XGBoost, LightGBM, CatBoost.
- Yorumlanabilirlik için `export_text`, `plot_tree`, permutation importance, SHAP.

### Kaynaklar

- Quinlan, J. R. (1986). Induction of Decision Trees. *Machine Learning*, 1, 81–106. [DOI 10.1007/BF00116251](https://doi.org/10.1007/BF00116251)
- Quinlan, J. R. (1993). *C4.5: Programs for Machine Learning*. Morgan Kaufmann.
- Mitchell, T. M. (1997). *Machine Learning*, Bölüm 3 (Decision Tree Learning, PlayTennis, reduced-error pruning). [Kitap sayfası](https://www.cs.cmu.edu/~tom/mlbook.html)
- Breiman, L. (1996). Bagging Predictors. *Machine Learning*, 24, 123–140. [DOI 10.1007/BF00058655](https://doi.org/10.1007/BF00058655)
- Breiman, L. (2001). Random Forests. *Machine Learning*, 45, 5–32. [DOI 10.1023/A:1010933404324](https://doi.org/10.1023/A:1010933404324)
- Freund, Y., Schapire, R. E. (1997). A decision-theoretic generalization of on-line learning and an application to boosting. *JCSS*, 55(1). [DOI 10.1006/jcss.1997.1504](https://doi.org/10.1006/jcss.1997.1504)
- Huffman, D. A. (1952). A Method for the Construction of Minimum-Redundancy Codes. *Proc. IRE*, 40(9). [DOI 10.1109/JRPROC.1952.273898](https://doi.org/10.1109/JRPROC.1952.273898)
- Hastie, Tibshirani, Friedman — *ESL*, §8.7 (bagging), Bölüm 9.2 (trees), 10 (boosting), 15 (random forests). [Açık erişim](https://hastie.su.domains/ElemStatLearn/)
