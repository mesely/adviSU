---
course: ML
course_title: "Machine Learning (CS 412)"
title: "Week 1 — Introduction to Machine Learning"
language: tr
source: ML/01_week1_introduction.md
covers:
  - "ML uygulama örnekleri (spam, object detection, machine translation, ranking, anomaly detection)"
  - "Learning paradigmaları: supervised, unsupervised, semi-supervised, reinforcement ve diğerleri"
  - "Mitchell'in \"learning\" tanımı, classification vs regression, error term, intrinsic error"
  - "Curse of dimensionality, underfitting / overfitting, popüler supervised modeller"
  - "Raw data → vector representation: distance metrics, normalization, feature extraction (time series, text, image, graph)"
sections:
  - {line: 46, title: "Applications of Machine Learning"}
  - {line: 68, title: "Different Learning Approaches"}
  - {line: 80, title: "What is Learning?"}
  - {line: 84, title: "Supervised Learning"}
  - {line: 104, title: "Classification vs Regression"}
  - {line: 136, title: "Adding More Features"}
  - {line: 142, title: "Intrinsic Error"}
  - {line: 148, title: "Simple Decision Tree"}
  - {line: 168, title: "Curse of Dimensionality"}
  - {line: 182, title: "Underfitting and Overfitting"}
  - {line: 193, title: "Some of the Popular Supervised Learning Methods"}
  - {line: 201, title: "Marrying Regression with Classification"}
  - {line: 210, title: "Learning to Place"}
  - {line: 217, title: "Starting with Raw Data"}
  - {line: 226, title: "Distance Metrics"}
  - {line: 276, title: "Feature Normalization"}
  - {line: 320, title: "Feature Extraction"}
  - {line: 414, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 422, title: "Endüstride"}
  - {line: 428, title: "Kaynaklar"}
---

## Week 1 — Introduction to Machine Learning

**Bu bölümde:**

- ML uygulama örnekleri (spam, object detection, machine translation, ranking, anomaly detection)
- Learning paradigmaları: supervised, unsupervised, semi-supervised, reinforcement ve diğerleri
- Mitchell'in "learning" tanımı, classification vs regression, error term, intrinsic error
- Curse of dimensionality, underfitting / overfitting, popüler supervised modeller
- Raw data → vector representation: distance metrics, normalization, feature extraction (time series, text, image, graph)

### Applications of Machine Learning

- **Spam Classification:** The input emails are processed by the classifier, which decides whether to send them to the spam folder or the inbox. Such classification can be achieved using linear classifiers, decision trees, or more complex deep learning models.

![Spam classification](../../../ML/fig/image1.png)

- **Object Classification and Detection:** This deals with classifying and detecting objects in images. Objects in the image are classified using models trained with data, for example, identifying cats, dogs, or ducks in a picture. This involves convolutional neural networks (CNNs) and object detection algorithms like YOLO or Faster R-CNN.

![Object classification vs detection](../../../ML/fig/image2.png)

- **Machine Translation:** Machine translation involves converting text from one language to another using natural language processing. Systems like Google Translate use machine learning models trained on vast amounts of language data to translate text between languages. These systems typically involve seq2seq (sequence-to-sequence) models and deep learning architectures. (Figürdeki örnek: Türkçe "o bir doktor" cinsiyetsizdir; eski sistem "he is a doctor" diyordu, yeni sistem iki çeviriyi birden veriyor — modelin veriden bias öğrenebildiğinin örneği.)

![Machine translation (gender-specific translations)](../../../ML/fig/image3.png)

- **Relevancy Ranking:** These ranking algorithms are optimized using reinforcement learning and ranking-based methods (learning-to-rank).

![Relevancy ranking](../../../ML/fig/image4.png)

- **Anomaly Detection:** Anomaly detection is a technique used to identify unusual patterns in data. It is often used to detect financial fraud or abnormal signals in healthcare data. The red points shown in the graphs represent anomalous data points.

![Anomaly detection](../../../ML/fig/image5.png)

### Different Learning Approaches

- **Supervised Learning:** This method involves training a model on labeled data. The model learns to map inputs to the correct outputs. For instance, classifying a cat in an image using labeled examples of cat images.
- **Unsupervised Learning:** Unlike supervised learning, this method works with unlabeled data. The model tries to find patterns and relationships in the data. An example is customer segmentation.
- **Semi-supervised Learning:** This approach combines both labeled and unlabeled data. It is useful when there is a small amount of labeled data and a large amount of unlabeled data. The model learns from the labeled data while improving its generalization using the unlabeled data.
- **Reinforcement Learning:** This approach involves an agent interacting with its environment to learn. The agent is rewarded or penalized based on how well it performs a given task. This is commonly used in learning game strategies (e.g., AlphaGo).
- **Other Paradigms:**
  - **Active Learning:** The model actively selects which data it needs to learn from, which helps reduce labeling costs. (Derste örnek: Leader Statements & Civil Conflict çalışması.)
  - **Curriculum Learning:** The model is trained gradually, starting with simpler tasks and progressing to more complex ones, which helps it generalize better.
  - **Multitask Learning:** The model learns multiple tasks simultaneously and shares knowledge across them.
  - **Zero-shot Learning:** The model gains the ability to perform tasks it has never seen before, which is particularly useful when data is limited.

### What is Learning?

> A computer program is said to learn from experience E with respect to some task T and some performance measure P, if its performance on T, as measured by P, improves with experience E. — Tom Mitchell (*Machine Learning*, 1997)

### Supervised Learning

- **Experience (E):** Information obtained about each instance and its label. For example, knowing that an image contains a cat is part of the model's experience.
- **Task (T):** To learn a class label or estimate a value. For instance, classifying an image or predicting a house price.
- **Performance (P):** Measured by how well the model predicts the label or how close it can estimate the value. Performance is evaluated through prediction accuracy (classification) or error (regression).
- **Example Supervised Learning Problems:**
  - Social media account: Is it a bot or a human?
  - Medical image: Cancerous or not?
  - Email content: Spam or not?
  - News article: Politics, sports, or magazine?
  - Speech recognition: "3" or "tree"?
  - Doge coin value: This example represents a **regression** problem.
- **Input Data and Target Values:** Input data consists of features (e.g., salary, age, debt), and the target is the class or label (e.g., whether or not to give credit, price prediction).
- **Notation:** Training set $T=\{(\mathbf{x}_i, y_i)\}_{i=1}^{N}$.
  - $\mathbf{x}_i$: the vector of features for the $i$-th training sample,
  - $y_i$: its target value (label),
  - $x_{ij}$: the $j$-th dimension of the $i$-th training sample (a scalar).

![Training: labeled examples → ML algorithm → model; testing: new unlabeled examples → model → predictions](../../../ML/fig/image6.png)

### Classification vs Regression

- **Classification:** This involves categorizing data into predefined classes (e.g., blue circles vs purple plus signs). Classification deals with **categorical** target variables (e.g., "spam" or "ham").
- **Regression:** This is used when the target variable is **continuous**; there is a trend between the data points. Regression focuses on numerical value prediction (e.g., house price).

#### Regression

![Sales vs TV advertising budget, with fitted line and residuals](../../../ML/fig/image7.png)

- The goal is to predict a target variable as a continuous value rather than a class label. For instance, the relationship between money spent on TV ads and sales can be analyzed using a regression model.
- The regression equation is:

$$
y_i = f(\mathbf{x}_i) + \epsilon_i
$$

  where $\mathbf{x}_i$ represents the input features, $y_i$ is the observed target and $f(\mathbf{x}_i)$ the predicted value; $\epsilon_i$ represents the error term.

#### Performance Measurement

- In regression, performance is measured by minimizing the error between predicted values and actual values. The error is computed as $\text{error}_i = y_i - f(\mathbf{x}_i)$.
- A common performance metric is **RMSE (Root Mean Square Error)**:

$$
\text{RMSE} = \sqrt{\frac{1}{N}\sum_{i=1}^{N}\big(y_i - f(\mathbf{x}_i)\big)^2}
$$

#### Error Term

- We assume that the labels $y_i$ are obtained from an underlying function $f(x)$ with some zero-mean error $\epsilon_i$ (yani $\mathbb{E}[\epsilon_i]=0$).
- Error terms account for any factors not taken into consideration in the model. It is assumed that these errors cancel each other out on average. The TV, radio and newspaper ads vs sales graphs show that predictions are never 100% accurate due to unmodeled factors.

### Adding More Features

![1D: overlapping classes; 2D: separable with a line](../../../ML/fig/image9.png)

The decision boundary in a 1D dataset might be complex, making it difficult to separate the classes. However, when more features are added (e.g., moving to a 2D dataset), the classes can be more clearly separated. This helps the model generalize better.

### Intrinsic Error

- The same input values (features) can lead to different outcomes (target). For example, the same advertising expenditure may result in different sales outcomes (season, economic conditions, competitor ads, customer preferences).
- Even with the best approach, we cannot solve all issues at once, leading to **intrinsic (irreducible) error**.
- Adding more features to the model can help explain differences between these entities and reduce intrinsic errors. So insufficient features, randomness, and complexity can lead to intrinsic error.

### Simple Decision Tree

A decision tree is a structure that makes decisions based on certain thresholds. For example, if the ALES score is less than 2.75, the application is rejected; otherwise, it is accepted.

- **Concept: Good Graduate School Candidate:**
  - Different hypotheses can be made about what constitutes a good candidate. For example, anyone with a GRE score $\geq 450$ or interview score $\geq 4$ can be accepted.
- By considering relevant attributes (such as GRE score, interview performance, topic match), hypotheses inconsistent with the observed data are eliminated.

| Sample | GPA | GRE | Interview Performance (IP) | Topic Match (TM) | Good Candidate |
|---|---|---|---|---|---|
| 1 | 3.7 | 500 | 4 | 1 | YES |
| 2 | 3.2 | 450 | 4 | 1 | YES |
| 3 | 3.8 | 400 | 3 | 0 | NO |

- Overly complex hypotheses may not generalize well. For instance, considering a specific attribute such as high school (HS $\neq$ D) might fit all the training data, but it could lead to rejecting future candidates based on irrelevant attributes. A simpler hypothesis that explains the data well is preferred (Occam's razor):

$$
\text{GRE} \geq 450 \;\land\; \text{IP} \geq 4 \;\land\; \text{GPA} \geq 3.1
$$

### Curse of Dimensionality

![One-hot encoding of 8 colours: 8 dimensions](../../../ML/fig/image11.png)

![Same colours with 2 features (Reddish / Bluish): 2 dimensions](../../../ML/fig/image12.png)

When the number of features increases, the data becomes sparse, and the model struggles to generalize. In a low-dimensional space, data points are densely packed, making classification easier. However, as dimensions increase, the **volume of the space grows exponentially**, so the amount of data needed to cover it also grows exponentially; distances between points become large and similar to each other, and meaningful patterns become harder to find. (Figürde: 8 rengi one-hot ile 8 boyutta temsil etmek yerine "Reddish/Bluish" gibi 2 anlamlı feature ile temsil etmek boyutu düşürüyor.)

![Curse of dimensionality: düzenli bir grid'in hücre sayısı boyutla üstel artar (D = 1, 2, 3).](../../../ML/fig/book_prml_fig1_21.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 1.21 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figürde her eksen 3 parçaya bölünüyor: $D = 1$'de 3, $D = 2$'de $3^2 = 9$, $D = 3$'te $3^3 = 27$ hücre var. Her hücreye en az birkaç örnek düşmesi için gereken veri miktarı da $3^D$ gibi üstel büyür — "volume grows exponentially" cümlesinin görsel hâli.

### Underfitting and Overfitting

- **Underfitting** occurs when a model is too simple to capture the underlying patterns in the data. This can be because the model lacks complexity, having too few parameters to adequately describe the data.
- **Overfitting** happens when the model becomes too complex and starts to memorize the noise and specific details of the training data, leading to excellent performance on the training set but poor generalization on unseen data.

![Model complexity arttıkça training error sürekli düşer, test error ise önce düşüp sonra yükselir.](../../../ML/fig/book_esl_fig2_11.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 2.11 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figürde sol uç (low complexity) underfitting bölgesi: high bias, low variance, iki hata da yüksek. Sağ uç overfitting bölgesi: training error (mavi) sıfıra yaklaşırken test error (kırmızı) tekrar artıyor. En iyi model test eğrisinin dibindeki complexity'dir.

### Some of the Popular Supervised Learning Methods

- **Linear Regression** is ideal for predicting continuous values, like predicting house prices based on features like square footage.
- **Logistic Regression** is suited for binary classification problems, such as classifying emails as spam or not spam.
- **Support Vector Machines (SVM)** are powerful for high-dimensional spaces and can perform well on both classification and regression tasks.
- **Decision Trees** are intuitive and easily interpretable, making them a great tool for complex classification tasks.
- **Random Forests and XGBoost** are ensemble methods that improve the performance of decision trees by combining multiple trees (Random Forest mainly reduces variance; boosting such as XGBoost mainly reduces bias).

### Marrying Regression with Classification

![Predicted vs actual one-year book sales for fiction / nonfiction with different models](../../../ML/fig/image13.png)

This graph illustrates how regression and classification models can work together to tackle a problem, such as predicting book sales.

- Regression helps predict continuous variables like sales figures, while classification identifies book categories (fiction / non-fiction).
- By combining these two approaches, we can achieve stronger predictions: after identifying the category, regression can predict sales accordingly.

### Learning to Place

- **Phase I: Creating Pairwise Classifications:** This phase involves comparing two items based on a given training set. A classifier is built to determine whether Item A is greater than or less than Item B.
- **Phase II: Finding Placement for New Items:** The learned pairwise comparisons from Phase I are used to decide where a new item should be placed among the existing items. Suppose we already have Items 1, 2, and 3 ranked. The task is to place Item 4 in the correct position relative to the others: each comparison votes $+1$ / $-1$ for each interval, and the interval with the highest total is chosen.

![Learning to place: votes for each interval](../../../ML/fig/image14.png)

### Starting with Raw Data

- **1D Data:** Text, audio, and time series.
- **2D Data:** Images, maps, etc.
- **3D Data:** Satellite images, videos, traffic flows.
- **Networks:** Although complex, they can often be represented as 2D data (adjacency matrix).

**Distance or Similarity Between Vector Representations:** Once the raw data is transformed into vector representations, the next step is to compute similarity or distance between these vectors.

### Distance Metrics

- **Euclidean Distance:** Measures the straight-line distance between two points.

$$
d(\mathbf{p},\mathbf{q}) = \sqrt{(q_1-p_1)^2 + (q_2-p_2)^2} \quad\text{(genel: } \sqrt{\textstyle\sum_i (q_i-p_i)^2}\text{)}
$$

- **Manhattan Distance:** Measures the distance following grid lines, like a path along city blocks.

$$
d(\mathbf{p},\mathbf{q}) = |q_1-p_1| + |q_2-p_2|
$$

- **Norm Distances:** These include 1-norm, 2-norm, and $p$-norm (Minkowski) distances. $p=1$ Manhattan, $p=2$ Euclidean verir:

$$
d_p(\mathbf{x},\mathbf{y}) = \Big(\sum_{i=1}^{n}|x_i-y_i|^p\Big)^{1/p}
$$

- **Cosine Similarity:** Measures the angular similarity between two vectors, focusing on their direction rather than magnitude.

$$
S_C(\mathbf{A},\mathbf{B}) = \cos(\theta) = \frac{\mathbf{A}\cdot\mathbf{B}}{\|\mathbf{A}\|\,\|\mathbf{B}\|} = \frac{\sum_{i=1}^{n}A_iB_i}{\sqrt{\sum_{i=1}^{n}A_i^2}\,\sqrt{\sum_{i=1}^{n}B_i^2}}
$$

  - **Cosine distance** $= 1 - \text{cosine similarity}$.

```python
>>> import numpy as np
>>> from sklearn.metrics import pairwise_distances
>>> from sklearn.metrics.pairwise import pairwise_kernels
>>> X = np.array([[2, 3], [3, 5], [5, 8]])
>>> Y = np.array([[1, 0], [2, 1]])
>>> pairwise_distances(X, Y, metric='manhattan')
array([[ 4.,  2.],
       [ 7.,  5.],
       [12., 10.]])
>>> pairwise_distances(X, metric='manhattan')
array([[0., 3., 8.],
       [3., 0., 5.],
       [8., 5., 0.]])
>>> pairwise_kernels(X, Y, metric='linear')
array([[ 2.,  7.],
       [ 3., 11.],
       [ 5., 18.]])
```

> Kaynak: [Pairwise metrics, Affinities and Kernels](https://scikit-learn.org/stable/modules/metrics.html) — scikit-learn 1.10 User Guide

### Feature Normalization

During preprocessing, normalization techniques help reduce the impact of varying scales of features. For example:

- **StandardScaler:** Transforms data to have a mean of 0 and a s.d. of 1: $x' = \frac{x-\mu}{\sigma}$.
- **MinMaxScaler:** Rescales data into a specific range, usually between 0 and 1: $x' = \frac{x-x_{\min}}{x_{\max}-x_{\min}}$.
- **RobustScaler** (median ve IQR kullanır, outlier'lara dayanıklı) and **Normalizer** (her örneği unit norm'a getirir) are other methods.

Normalization is essential because it ensures that no feature dominates the model just due to its larger scale, helping the model learn more effectively. (Ayrıntı ve figür: Week 4 — KNN.)

```python
>>> from sklearn import preprocessing
>>> import numpy as np
>>> X_train = np.array([[ 1., -1.,  2.],
...                     [ 2.,  0.,  0.],
...                     [ 0.,  1., -1.]])
>>> scaler = preprocessing.StandardScaler().fit(X_train)
>>> scaler
StandardScaler()

>>> scaler.mean_
array([1., 0., 0.33])

>>> scaler.scale_
array([0.81, 0.81, 1.24])

>>> X_scaled = scaler.transform(X_train)
>>> X_scaled
array([[ 0.  , -1.22,  1.33 ],
       [ 1.22,  0.  , -0.267],
       [-1.22,  1.22, -1.06 ]])
```

```python
>>> min_max_scaler = preprocessing.MinMaxScaler()
>>> X_train_minmax = min_max_scaler.fit_transform(X_train)
>>> X_train_minmax
array([[0.5       , 0.        , 1.        ],
       [1.        , 0.5       , 0.33333333],
       [0.        , 1.        , 0.        ]])
```

> Kaynak: [Preprocessing data](https://scikit-learn.org/stable/modules/preprocessing.html) — scikit-learn 1.10 User Guide, §Standardization / §Scaling features to a range

### Feature Extraction

Different algorithms or techniques may extract different features from the same dataset. The goal is to select or extract features that best represent the data for learning meaningful relationships.

#### Data Representation is Important

When the data representation is transformed into polar coordinates $(x,y)\rightarrow(r,\theta)$, the two concentric classes become separable with a single vertical line. This illustrates the idea that changing the data's representation can make a previously complex problem easier to solve.

![Cartesian vs polar representation](../../../ML/fig/image19.png)

#### One-Hot Encoding

One-hot encoding is a common method used to transform categorical data into a numerical format: each category becomes its own binary column (bkz. yukarıdaki renk tablosu).

```python
>>> enc = preprocessing.OneHotEncoder()
>>> X = [['male', 'from US', 'uses Safari'], ['female', 'from Europe', 'uses Firefox']]
>>> enc.fit(X)
OneHotEncoder()
>>> enc.transform([['female', 'from US', 'uses Safari'],
...                ['male', 'from Europe', 'uses Safari']]).toarray()
array([[1., 0., 0., 1., 0., 1.],
       [0., 1., 1., 0., 0., 1.]])
```

> Kaynak: [Preprocessing data — Encoding categorical features](https://scikit-learn.org/stable/modules/preprocessing.html) — scikit-learn 1.10 User Guide

#### Discretize or Binarize

**1. SAX Method (Symbolic Aggregate approXimation of Time Series)**

SAX simplifies a time series by representing it using a limited set of symbols. Here's how it works:

- **Time Series:** The graph shows a time series ($n = 224$), representing the continuous change of a signal over time.
- **PAA (Piecewise Aggregate Approximation):** The time series is divided into segments (for example, a window size of $w = 32$). The average of each segment is taken to create a simplified representation. This allows data compression by using the averages rather than all the points in the series.
- **Gaussian Curve and Breakpoints:** The (z-normalized) series is assumed to follow a Gaussian distribution. Breakpoints ($\beta_1 = 0.43$, $\beta_2 = -0.43$) divide the Gaussian into equal-probability regions, and each PAA segment is assigned the symbol of the region its mean falls into: high segments get "c", middle "b", low "a". This transforms the time series into a symbolic representation.

![SAX: PAA, breakpoints, SAX word "cbaabcb" and its binary coding](../../../ML/fig/image20.png)

**2. Binarization**

- **SAX Word:** The symbols generated from the time series form a word, such as "cbaabcb" (word size 7, alphabet size 3).
- **Binarization:** These symbols can then be simplified or converted into binary values (e.g., "c" becomes 1, "a" becomes 0). This binary coding simplifies the representation of data and is often used in machine learning models to make data easier to process.

#### Standard Statistical Metrics (time series)

- **Mean:** The average value of the data.
- **Min and Max:** The minimum and maximum values in the data set.
- **Std (Standard Deviation):** A measure of the spread or dispersion of the data.
- **Area Under the Time Series:** The area under the time series curve, which typically represents the total energy or the overall change in the signal.

#### Entropy

- **Entropy** measures the uncertainty or randomness in a data set. It is used to quantify the amount of information or disorder in a signal: $H = -\sum_i p_i \log_2 p_i$.
  - If a signal is very regular, the entropy is low. If the signal is highly random or disordered, the entropy is high.
- Example of signals with different levels of entropy (sembol frekanslarına göre):
  - **Low Entropy:** The same characters are repeated (AAAAAAA) → $H = 0$ bit.
  - **Medium Entropy:** Some characters change, but the structure is still somewhat regular (AAAABBCC) → $p = (0.5, 0.25, 0.25)$, $H = 1.5$ bit.
  - **High Entropy:** Different characters appear equally often (AABBCCDD) → $p = (0.25,0.25,0.25,0.25)$, $H = 2$ bit.

#### Autocorrelation

Autocorrelation measures how much a time series is related to its past values. It is used to analyze how data points at different times are related to each other.

- The autocorrelation function (ACF) calculates the correlation between the current and lagged ($k$ adım geciktirilmiş) versions of the signal.

#### Fourier Transform or Power Spectrum Derived Features

Another method used to extract features from time series is the Fourier Transform, which converts a time-domain signal into the frequency domain. By doing so, we can identify which frequency components dominate in the signal.

- **Time Domain:** This shows the raw signal.
- **Frequency Domain:** This shows the frequency components of the signal after applying the Fourier transform.

![Time domain vs frequency domain](../../../ML/fig/image21.png)

#### Extraction from Other Data Types

- **Extraction from Text:**
  - **Vector Space Models:** Represents words and documents as mathematical vectors to measure similarity.
  - **Term Frequencies:** Counts how often a word appears in a document.
  - **TF-IDF:** Measures word importance by considering its frequency in the document and rarity across multiple documents.
  - **N-grams:** Looks at sequences of words to capture patterns.
  - **Stemming, Lemmatization, POS-Tagging:** Techniques to reduce, tag, and filter words for analysis.
- **Extraction from Image:**
  - **Corner Detection:** Finds important edges or corners in an image (e.g., Harris, Shi-Tomasi).
  - **SIFT:** Detects key points in images regardless of scale or transformations.
  - **HAAR Features:** Used in tasks like face detection to extract specific patterns.
  - **Patches:** Small sections of an image analyzed for feature extraction.
- **Extraction from Graphs:**
  - **Node Level Features:** Focus on properties like degree and clustering around individual nodes.
  - **Graph Level Measures:** Analyze overall graph structure (e.g., density, modularity, shortest paths).

(Hepsinin ayrıntısı Week 2'de.)

### Sık yapılan hatalar / sınav tuzakları

- "Doge coin value" gibi **sürekli** bir hedef regression'dır; "bot mu insan mı" classification'dır.
- Training error'ın düşük olması iyi model demek değildir (overfitting). Performans her zaman görülmemiş veri üzerinde ölçülür.
- Feature eklemek ayrılabilirliği artırabilir ama çok fazla feature curse of dimensionality'ye yol açar — ikisi birlikte düşünülmeli.
- Distance tabanlı yöntemlerde scaling unutulursa büyük ölçekli feature mesafeyi domine eder.
- Cosine similarity bir "distance" değildir; $1-\cos$ bile triangle inequality'yi her zaman sağlamaz.

### Endüstride

- Preprocessing: `sklearn.preprocessing` (`StandardScaler`, `MinMaxScaler`, `RobustScaler`, `OneHotEncoder`), genelde `Pipeline` / `ColumnTransformer` içinde.
- Time series feature extraction: `tsfresh`, `sktime`; SAX için `pyts` / `tslearn`; FFT için `numpy.fft`, `scipy.signal`.
- Mesafe/benzerlik: `sklearn.metrics.pairwise`, büyük ölçekte vektör veritabanları (FAISS, pgvector).

### Kaynaklar

- Mitchell, T. M. (1997). *Machine Learning*. McGraw-Hill. [Yazarın kitap sayfası](https://www.cs.cmu.edu/~tom/mlbook.html)
- Hastie, T., Tibshirani, R., Friedman, J. (2009). *The Elements of Statistical Learning*, 2nd ed. Springer — Bölüm 2 (curse of dimensionality). [Açık erişim](https://hastie.su.domains/ElemStatLearn/)
- Bishop, C. M. (2006). *Pattern Recognition and Machine Learning*. Springer — Bölüm 1. [Açık erişim PDF sayfası](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)
- Lin, J., Keogh, E., Lonardi, S., Chiu, B. (2003). A symbolic representation of time series, with implications for streaming algorithms. *DMKD Workshop, SIGMOD*. [DOI 10.1145/882082.882086](https://doi.org/10.1145/882082.882086)
- scikit-learn User Guide: [Preprocessing data](https://scikit-learn.org/stable/modules/preprocessing.html), [Pairwise metrics](https://scikit-learn.org/stable/modules/metrics.html)
