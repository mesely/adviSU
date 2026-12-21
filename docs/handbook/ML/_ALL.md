---
title: "ML Notes — CS 412 Machine Learning"
lang: tr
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

![Spam classification](fig/image1.png)

- **Object Classification and Detection:** This deals with classifying and detecting objects in images. Objects in the image are classified using models trained with data, for example, identifying cats, dogs, or ducks in a picture. This involves convolutional neural networks (CNNs) and object detection algorithms like YOLO or Faster R-CNN.

![Object classification vs detection](fig/image2.png)

- **Machine Translation:** Machine translation involves converting text from one language to another using natural language processing. Systems like Google Translate use machine learning models trained on vast amounts of language data to translate text between languages. These systems typically involve seq2seq (sequence-to-sequence) models and deep learning architectures. (Figürdeki örnek: Türkçe "o bir doktor" cinsiyetsizdir; eski sistem "he is a doctor" diyordu, yeni sistem iki çeviriyi birden veriyor — modelin veriden bias öğrenebildiğinin örneği.)

![Machine translation (gender-specific translations)](fig/image3.png)

- **Relevancy Ranking:** These ranking algorithms are optimized using reinforcement learning and ranking-based methods (learning-to-rank).

![Relevancy ranking](fig/image4.png)

- **Anomaly Detection:** Anomaly detection is a technique used to identify unusual patterns in data. It is often used to detect financial fraud or abnormal signals in healthcare data. The red points shown in the graphs represent anomalous data points.

![Anomaly detection](fig/image5.png)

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

![Training: labeled examples → ML algorithm → model; testing: new unlabeled examples → model → predictions](fig/image6.png)

### Classification vs Regression

- **Classification:** This involves categorizing data into predefined classes (e.g., blue circles vs purple plus signs). Classification deals with **categorical** target variables (e.g., "spam" or "ham").
- **Regression:** This is used when the target variable is **continuous**; there is a trend between the data points. Regression focuses on numerical value prediction (e.g., house price).

#### Regression

![Sales vs TV advertising budget, with fitted line and residuals](fig/image7.png)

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

![1D: overlapping classes; 2D: separable with a line](fig/image9.png)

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

![One-hot encoding of 8 colours: 8 dimensions](fig/image11.png)

![Same colours with 2 features (Reddish / Bluish): 2 dimensions](fig/image12.png)

When the number of features increases, the data becomes sparse, and the model struggles to generalize. In a low-dimensional space, data points are densely packed, making classification easier. However, as dimensions increase, the **volume of the space grows exponentially**, so the amount of data needed to cover it also grows exponentially; distances between points become large and similar to each other, and meaningful patterns become harder to find. (Figürde: 8 rengi one-hot ile 8 boyutta temsil etmek yerine "Reddish/Bluish" gibi 2 anlamlı feature ile temsil etmek boyutu düşürüyor.)

![Curse of dimensionality: düzenli bir grid'in hücre sayısı boyutla üstel artar (D = 1, 2, 3).](fig/book_prml_fig1_21.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 1.21 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figürde her eksen 3 parçaya bölünüyor: $D = 1$'de 3, $D = 2$'de $3^2 = 9$, $D = 3$'te $3^3 = 27$ hücre var. Her hücreye en az birkaç örnek düşmesi için gereken veri miktarı da $3^D$ gibi üstel büyür — "volume grows exponentially" cümlesinin görsel hâli.

### Underfitting and Overfitting

- **Underfitting** occurs when a model is too simple to capture the underlying patterns in the data. This can be because the model lacks complexity, having too few parameters to adequately describe the data.
- **Overfitting** happens when the model becomes too complex and starts to memorize the noise and specific details of the training data, leading to excellent performance on the training set but poor generalization on unseen data.

![Model complexity arttıkça training error sürekli düşer, test error ise önce düşüp sonra yükselir.](fig/book_esl_fig2_11.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 2.11 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figürde sol uç (low complexity) underfitting bölgesi: high bias, low variance, iki hata da yüksek. Sağ uç overfitting bölgesi: training error (mavi) sıfıra yaklaşırken test error (kırmızı) tekrar artıyor. En iyi model test eğrisinin dibindeki complexity'dir.

### Some of the Popular Supervised Learning Methods

- **Linear Regression** is ideal for predicting continuous values, like predicting house prices based on features like square footage.
- **Logistic Regression** is suited for binary classification problems, such as classifying emails as spam or not spam.
- **Support Vector Machines (SVM)** are powerful for high-dimensional spaces and can perform well on both classification and regression tasks.
- **Decision Trees** are intuitive and easily interpretable, making them a great tool for complex classification tasks.
- **Random Forests and XGBoost** are ensemble methods that improve the performance of decision trees by combining multiple trees (Random Forest mainly reduces variance; boosting such as XGBoost mainly reduces bias).

### Marrying Regression with Classification

![Predicted vs actual one-year book sales for fiction / nonfiction with different models](fig/image13.png)

This graph illustrates how regression and classification models can work together to tackle a problem, such as predicting book sales.

- Regression helps predict continuous variables like sales figures, while classification identifies book categories (fiction / non-fiction).
- By combining these two approaches, we can achieve stronger predictions: after identifying the category, regression can predict sales accordingly.

### Learning to Place

- **Phase I: Creating Pairwise Classifications:** This phase involves comparing two items based on a given training set. A classifier is built to determine whether Item A is greater than or less than Item B.
- **Phase II: Finding Placement for New Items:** The learned pairwise comparisons from Phase I are used to decide where a new item should be placed among the existing items. Suppose we already have Items 1, 2, and 3 ranked. The task is to place Item 4 in the correct position relative to the others: each comparison votes $+1$ / $-1$ for each interval, and the interval with the highest total is chosen.

![Learning to place: votes for each interval](fig/image14.png)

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

![Cartesian vs polar representation](fig/image19.png)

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

![SAX: PAA, breakpoints, SAX word "cbaabcb" and its binary coding](fig/image20.png)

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

![Time domain vs frequency domain](fig/image21.png)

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

![Document–term matrix for three short documents](fig/image22.png)

- Each document is turned into a vector, where each dimension corresponds to a specific word. For three documents ("I like this article", "I like medium", and "I like data"), the presence or absence of words in each document is indicated by 1s and 0s.
- Cosine similarity is used to measure the angle between document vectors (or a document and a query $\mathbf{q}$) to determine their similarity. Documents that share more words will have vectors pointing in a similar direction, and their cosine similarity will be closer to 1:

$$
\cos(\mathbf{d}_j,\mathbf{q}) = \frac{\mathbf{d}_j\cdot\mathbf{q}}{\|\mathbf{d}_j\|\,\|\mathbf{q}\|} = \frac{\sum_{i=1}^{N} w_{i,j}\,w_{i,q}}{\sqrt{\sum_{i=1}^{N} w_{i,j}^2}\,\sqrt{\sum_{i=1}^{N} w_{i,q}^2}}
$$

  Burada $w_{i,j}$: $i$. terimin $j$. dokümandaki ağırlığı (0/1, count ya da TF-IDF).

![Document vectors d1, d2 and query q; angles between them](fig/image23.png)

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

![Sliding window over running text and the resulting (input, output) dataset](fig/image24.png)

![word2vec'in iki mimarisi: CBOW bağlamdan merkez kelimeyi, Skip-gram merkez kelimeden bağlamı tahmin eder.](fig/paper_mikolov2013_fig1.png)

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

![Object classification pipeline: input → preprocessing → feature extraction → classifier](fig/image25.png)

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

![Flat, edge and corner regions](fig/image26.png)

#### Haar Cascades for Face Detection

The Haar Cascade technique (Viola & Jones, 2001) uses different "masks" (black and white rectangles) to detect features of faces in images. These rectangular features capture contrast between areas like the eyes, nose, and cheeks (feature değeri = beyaz bölge piksel toplamı − siyah bölge piksel toplamı). The presence of such contrast helps classify whether a region of the image is likely to contain a face.

![Haar-like features on a face image](fig/image27.png)

#### Convolutional Neural Networks (CNNs)

The CNN example illustrates how features are extracted hierarchically from an image (VGG-16 on a cat image).

![VGG-16: features → prediction "Egyptian cat" 95%](fig/image28.png)

- **Input:** The image of a cat goes through several layers of convolutional filters that extract features like edges, textures, and parts of the object.
- **Feature Extraction:** By applying convolutional filters and pooling layers, CNNs progressively abstract the image from lower-level (edges) to higher-level representations (entire objects).
- **Classification:** After extracting the features, the network predicts that the image most likely contains an "Egyptian cat" with 95% probability.

CNNs are widely used in image recognition tasks; they learn feature hierarchies that make them powerful for visual data analysis (ayrıntı: Week 8).

### Network Data

#### Network Types

![Undirected, directed, weighted + directed, weighted + bipartite, multiplex](fig/image29.png)

#### Representation for Network Data

![Adjacency matrices for simple, weighted-directed and multiplex networks](fig/image30.png)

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

![Local clustering coefficient: c = 1, 1/3, 0](fig/image31.png)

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

![Same density of X_i for Y=1 and Y=-1: irrelevant feature](fig/image33.png)

#### Individual Feature Relevance

$X_i$ has different distributions for $Y = 1$ and $Y = -1$ (different means $\mu_+$, $\mu_-$). This difference indicates that $X_i$ is useful for predicting the class label. The ROC curve on the left shows the sensitivity vs (1 − specificity) trade-off when thresholding $X_i$ alone, and the area under the curve (AUC) measures the relevance of this single feature (AUC = 0.5 → irrelevant).

![ROC/AUC of a single feature and its class-conditional distributions](fig/image34.png)

#### Correlation and Mutual Information

- **Correlation ($R$):** Measures the **linear** relationship between two variables $X$ and $Y$. $R = 1$ is perfect positive linear correlation, $-1$ perfect negative, and $0$ no linear relationship.
- **Mutual Information (MI):** Captures any kind of dependency between the variables:

$$
I(X;Y) = \sum_{x}\sum_{y} p(x,y)\log\frac{p(x,y)}{p(x)p(y)}
$$

  In the slide's first example $R = 0.02$ and $MI = 1.03$ nat: the low correlation indicates almost no linear relationship, but the clearly non-zero MI shows a strong non-linear relationship.

![R vs MI on non-linear dependencies](fig/image35.png)

- Bunu şöyle düşün: predicting plant growth from temperature. Temperature ($X$) and growth ($Y$) might not have a simple linear relationship (so $R$ is close to zero), but an intricate non-linear relationship that mutual information can uncover.

#### Univariate Selection May Fail

In the left plot, features $x_1$ and $x_2$ are jointly important for predicting the target, but looking at each feature individually (the projections on the axes), you might not see the importance of $x_1$ or $x_2$. In the right plot (XOR-like pattern), each feature alone is useless and only their combination separates the classes — individual (univariate) selection fails to capture the combined effect.

![Univariate selection may fail](fig/image36.png)

#### Filters vs Wrappers

Main goal: rank subsets of useful features.

![Filter: all features → filter → subset → predictor; Wrapper: multiple subsets evaluated by the predictor](fig/image37.png)

- **Filter Methods:** Use statistical techniques to rank features based on their relationship with the target variable. They do not involve model training, making them computationally efficient (Chi-square, correlation).
  - **Disadvantage:** They don't consider how features interact when used together in a model.
- **Wrapper Methods:** Train a machine learning model on various subsets of features and evaluate the performance to select the best subset. They consider interactions between features, but are computationally expensive.
  - **Advantages:** Usually more accurate, because they evaluate the actual model's performance; best for complex problems where interactions between features are important (derste Mitchell'in örneği).
  - **Disadvantages:** Computationally expensive and prone to overfitting (to the validation data) because of the repeated model training.

#### Wrapper Approach: Feature Subset Creation

- **Sequential Forward Selection:** Progressively adds the feature that improves performance most. Since you start with a specific feature and add others greedily, you may miss some feature combinations. E.g., you started by adding $x_1$, but $x_3$ and $x_5$ together were the perfect combination.
- **Recursive Backward Elimination:** Features are progressively removed if they do not contribute significantly to the model's performance.
- **Simulated Annealing & Genetic Algorithms:** Random olarak bazı feature'ları silip bazılarını eklediği için, örneğin $x_1$ ile $x_5$ çok iyi bir combined feature oluyorsa onu kaçırma şansımız azalıyor.

![Forward mı backward mı? Üç değişkenin ikili scatter plot'ları ve köşegende tek değişkenli histogramlar.](fig/paper_guyon2003_fig4.png)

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

![Feature selection algorithms by complexity](fig/image40.png)

### Generalization Error

The generalization error (or true error) refers to how well a model performs on unseen, real-world data. A model might perform exceptionally well on the training set, but this is not always an indication of its performance on the test set.

### Misclassification Rate and Confusion Matrix

The misclassification rate measures how often the predicted label does not match the actual label ($I(\cdot)$ = indicator function):

$$
\text{Error} = \frac{1}{n}\sum_{i=1}^{n} I(y_i \neq \hat{y}_i)
$$

#### Confusion Matrix

![Confusion matrix example](fig/image42.png)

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

![Thresholds A, B, C on the class-probability axis and the resulting ROC points](fig/image46.png)

$$
TPR = \frac{TP}{P}, \qquad FPR = \frac{FP}{N}
$$

($P$ = number of actual positives, $N$ = number of actual negatives.) Örneğin threshold C'de (10 pozitif, 10 negatif): C'nin sağında 3 kırmızı (pozitif) nokta var, hiç mavi yok → $TPR = 3/10 = 0.3$, $FPR = 0/10 = 0$. (Figürde "= 0.5" yazıyor; $3/10$ aslında $0.3$'tür.) Threshold'u sola (B, A) kaydırdıkça hem TPR hem FPR artar ve ROC eğrisinin noktaları elde edilir.

Direkt olarak 0.5 threshold seçilebilir fakat bir dezavantajı, skorların (score'ların) taşıdığı bilgiyi kaybetmiş olmamız. O yüzden tüm aralıkları test edip en iyi threshold'u seçebilirsin.

### Area Under the Curve (ROC–AUC)

The ROC curve evaluates model performance across **all** possible thresholds:

- The Y-axis is the True Positive Rate (TPR); the X-axis is the False Positive Rate (FPR).
- **AUC (Area Under the Curve)** measures how well the model separates the classes. AUC = 0.76 means: if we pick a random positive and a random negative instance, the model gives the positive one a higher score 76% of the time.

![ROC curves: perfect, better, good and random classifiers](fig/image48.png)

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

![5-fold cross-validation](fig/image49.png)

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

![Discriminative: directly estimate P(y|x); Generative: estimate P(x|y) to deduce P(y|x)](fig/image50.png)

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

## Week 3 — Decision Trees and Ensemble Learning

**Bu bölümde:**

- Decision tree problem setting, axis-parallel decision boundaries, top-down induction (ID3)
- Huffman coding sezgisi → entropy, conditional entropy, mutual information / information gain
- Regression trees, overfitting, reduced-error pruning, artıları / eksileri
- Ensemble learning: bias–variance trade-off, averaging, bagging, boosting (AdaBoost), Random Forest

### Decision Tree

A decision tree is an algorithm that classifies data by splitting it at nodes based on features. At each node, the feature that provides the best split is selected, and the data is divided accordingly. This continues until the leaves are reached, which represent the classification result.

![Mammal classification tree (left) and PlayTennis tree with its data (right)](fig/image51.png)

- **Mammal example:** For warm-blooded animals, the next question is whether they give birth. If yes (and four-legged), they are mammals; if no, they are non-mammals. Cold-blooded animals are directly classified as "non-mammals". Body temperature is the best feature for the first split because cold-blooded animals are always non-mammals.
- **PlayTennis example:** The data is first split on **Outlook** (sunny, overcast, rain); then **Humidity** (under sunny) and **Wind** (under rain) are queried for further splits.

These attributes improve the classification, showing how the tree progressively splits on the most informative features.

### Problem Setting

Decision trees divide the feature space into **axis-parallel (hyper-)rectangles**. Continuous and multidimensional data is separated piece-wise, and each region is assigned a label.

- **Instance space $X$:** Each instance $\mathbf{x}\in X$ is a feature vector, e.g. `<Humidity=low, Wind=weak, Outlook=rain, Temp=hot>`.
- **Target function $f: X\rightarrow Y$:** The unknown function mapping a feature vector to a class. $Y$ is discrete (specific categories).
- **Hypothesis set $H$:** Each hypothesis $h$ is a decision tree. $h$ sorts $\mathbf{x}$ down the branches until it reaches a leaf, which provides the classification.

![Axis-parallel decision boundary and the corresponding tree](fig/image52.png)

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

![ID3 paper'ındaki basit karar ağacı: kökte outlook, altında humidity ve windy; yapraklar P/N sınıfları.](fig/paper_quinlan1986_fig2.png)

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

![Huffman tree](fig/image54.png)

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

![Entropy of a coin vs P(heads): more uncertainty, more entropy](fig/image56.png)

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

![Parent (30 instances) split into 17 and 13 instances](fig/image60.png)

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

![Gain(S, Humidity) = 0.151 vs Gain(S, Wind) = 0.048](fig/image62.png)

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

![Regression tree split sketch](fig/image63.png)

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

![Spam verisinde ağaç boyutuna göre 10-fold CV hatası (mavi) ve test hatası (turuncu); üst eksende cost-complexity parametresi alpha.](fig/book_esl_fig9_4.png)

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

![Decision tree vs random forest decision boundaries on three datasets](fig/image65.png)

### Bias vs Variance Trade-Off

**Generalization error curve:** As model complexity increases, the generalization error (red curve) first decreases, but eventually increases again — too much complexity leads to overfitting.

![Bias–variance trade-off and the bullseye diagrams](fig/image66.png)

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

![Tek ağacın test hatası (üstteki kesikli çizgi) ile bootstrap örnek sayısı arttıkça bagged trees'in test hatası; altta Bayes hatası.](fig/book_esl_fig8_10.png)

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

![AdaBoost: three weak learners combined into a strong one](fig/image68.png)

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

![Bootstrap + random feature subsets → many trees → vote (bagging)](fig/image69.png)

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

![Spam verisinde ağaç sayısına göre test hatası: bagging, random forest ve gradient boosting.](fig/book_esl_fig15_1.png)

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

![New point P and its nearest neighbors from classes A, B, C](fig/image70.png)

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

![1-NN decision boundary](fig/image71.png)

![Decision boundaries for k = 1, 3, 5, 7](fig/image72.png)

- **$k = 1$:** The model places heavy emphasis on individual data points, giving very detailed but jagged boundaries. The model tends to overfit, trying to classify every training point perfectly, which may hurt test performance.
- **$k = 3$:** The boundaries become a bit smoother. Overfitting is reduced, but the model still remains relatively complex.
- **$k = 5$:** The boundaries smooth out further; as more neighbors are considered, generalization improves.
- **$k = 7$:** The smoothest and simplest boundaries. The model classifies more generally without focusing on individual points — in this example the best balance between training and test performance.

![ESL'in iki sınıflı simülasyon verisinde 15-nearest-neighbor sınıflandırıcısının karar sınırı.](fig/book_esl_fig2_2.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 2.2 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figürde $k = 15$: turuncu ve mavi bölgeler 15 komşunun majority vote'uyla belirleniyor. Sınır $k=1$'e göre çok daha düzgün, ama yine de lineer bir sınırdan çok daha esnek. Kitabın Figure 2.3'ü aynı veride 1-NN'i gösterir; orada her training noktası doğru sınıflanır (training error = 0) ve sınır parça parça adacıklara dönüşür.

### Error Rates and $k$

![Predictive error on training and test data vs k](fig/image73.png)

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

![Distance dominated by the large-scale feature vs after scaling](fig/image74.png)

- **Left:** Two features $x_1$ and $x_2$ on different scales: if $x_1$ has very large values and $x_2$ very small ones, the distance between two points is dominated by $x_1$, which can mislead the predictions (en yakın komşu sadece $x_1$'e göre belirlenir).
- **Right:** After scaling, both features contribute comparably to the distance, giving a fairer distance measurement and better model performance. (Figürde $x_1$ ekseni $\alpha x_1$ ile ölçeklenince en yakın komşu değişiyor.)

![Original data vs StandardScaler, MinMaxScaler, RobustScaler, Normalizer](fig/image75.png)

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

![kNN regression with k = 1, 2, 3 at x = 4](fig/image76.png)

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

![Birim küpte, verinin belli bir oranını yakalayan alt küpün kenar uzunluğu; farklı boyut sayıları p için.](fig/book_esl_fig2_6.png)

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

## Week 5 — Regression

**Bu bölümde:**

- Curve fitting yöntemleri: linear, quadratic, logarithmic, exponential, LOESS, logistic, piecewise, ridge
- Simple / multiple / polynomial regression ve matris formu $\mathbf{y} = X\boldsymbol\beta + \boldsymbol\varepsilon$
- OLS estimator'ının türetilmesi (normal equations, $\beta_0$ ve $\beta_1$ kapalı formu)
- Overfitting, Ridge (L2) / Lasso (L1) regularization ve $\lambda$'nın etkisi; bias–variance tradeoff
- Logistic regression (sigmoid, log-odds), korelasyon ve t-test, SST / SSE / SSR ve $R^2$

### Curve Fitting Methods

- **Linear Regression:** Fits a straight line through the data, assuming a constant rate of change. It implies that the relationship between the variables is linear.
- **Quadratic Regression:** Fits a polynomial (2nd-degree) curve to the data, allowing for bends; may capture accelerating or decelerating trends.
- **Logarithmic Regression:** Captures data that grows quickly but then slows down. Often used for diminishing returns or saturation scenarios.
- **Exponential Regression:** Models rapid growth, used when growth accelerates quickly and consistently.
- **LOESS:** A non-parametric (local) regression method that adapts to the data's local structure; commonly used for complex and non-linear trends.
- **Logistic Regression:** Models binary or categorical outcomes; often used to show probabilistic events (e.g., pass/fail, true/false).
- **Piecewise Regression:** Fits different regressions to segments of the data; useful when there is a known change point (e.g., after an event or intervention).
- **Connected Lines:** Not a true regression method — it just connects the dots to make a continuous curve (her noktadan geçer, yani training data'yı ezberler).
- **Confidence Interval:** Provides a range of values that is likely (e.g., %95) to contain the true regression line, adding uncertainty estimates around the predictions.
- **Ridge Regression:** Regularizes the coefficients to prevent overfitting in high-dimensional data; useful for multicollinearity.

### 1. Simple Linear Regression

$$
y(x) = w_0 + w_1 x
$$

- We model the relationship between a single input feature $x$ and a target variable $y$. The goal is to find the best-fitting straight line that represents the data points.
  - $w_0$: **Intercept** (the value of $y$ when $x=0$)
  - $w_1$: **Slope** (how much $y$ changes for a unit change in $x$)
- **Example:** Predicting someone's weight based on their height. If height is the feature $x$, the model finds a line that fits the height–weight relationship.

### 2. Multiple Linear Regression

$$
y(\mathbf{x}) = w_0 + w_1 x_1 + w_2 x_2 + \dots + w_n x_n
$$

- We extend the simple model by including multiple input features $x_1, x_2, \dots, x_n$. Each feature has its own weight, and the goal is to find the combination of weights that best predicts the target $y$.
  - $w_0$: Intercept
  - $w_1, w_2, \dots, w_n$: Weights for each feature $x_1, x_2, \dots, x_n$
- **Example:** Predicting someone's weight based on multiple factors such as height ($x_1$), age ($x_2$) and gender ($x_3$).

### 3. Polynomial Regression

$$
y(x) = w_0 + w_1 x + w_2 x^2 + \dots + w_M x^M
$$

- An extension of linear regression where the relationship between input and target is modeled as an $M$th-degree polynomial. Instead of a straight line, it fits a curve.
  - $w_0$: Intercept
  - $w_1 x + w_2 x^2 + \dots$: Polynomial terms to capture non-linear relationships.
- **Example:** Predicting the trajectory of a rocket over time. A curve fits the data better, especially if the motion is influenced by gravity, which results in a parabolic trajectory.
- Model $x$'e göre non-linear ama **weight'lere göre hâlâ linear** — bu yüzden "linear regression" çatısı altında çözülür (aşağıya bkz.).

### 4. Logistic Regression (kısa giriş)

Logistic regression is used for **binary classification** problems.

$$
y = \sigma(z) = \frac{1}{1+e^{-z}}, \qquad z = \beta_0 + \beta_1 x_1 + \dots + \beta_n x_n
$$

- The model outputs a probability value, which is converted into a binary class using a threshold (genelde 0.5).
- The relationship between the input features and the target class is modeled using the **log-odds** (ayrıntı aşağıda, "Logistic Regression" bölümünde).

### Matris Formu

$N$ örnek ve $d$ feature için tüm denklemleri tek seferde yazarız:

$$
\mathbf{y} = X\boldsymbol\beta + \boldsymbol\varepsilon
$$

$$
\begin{bmatrix} y_1 \\ y_2 \\ \vdots \\ y_N \end{bmatrix}
=
\begin{bmatrix}
1 & x_{11} & x_{12} & \dots & x_{1d} \\
1 & x_{21} & x_{22} & \dots & x_{2d} \\
\vdots & & & & \vdots \\
1 & x_{N1} & x_{N2} & \dots & x_{Nd}
\end{bmatrix}
\begin{bmatrix} \beta_0 \\ \beta_1 \\ \vdots \\ \beta_d \end{bmatrix}
+
\begin{bmatrix} \varepsilon_1 \\ \varepsilon_2 \\ \vdots \\ \varepsilon_N \end{bmatrix},
\qquad
X = \begin{bmatrix} \mathbf{x}_1^T \\ \mathbf{x}_2^T \\ \vdots \\ \mathbf{x}_N^T \end{bmatrix}
$$

- $X$: **design matrix** ($N \times (d+1)$); ilk sütundaki 1'ler intercept $\beta_0$ içindir.
- $\boldsymbol\varepsilon$: noise / error terimi.

**Mini örnek (el notu):** İki nokta $(x_1, y_1) = (1, 5)$ ve $(x_2, y_2) = (2, 7)$. Doğru $f(x) = mx + n$ olsun:

$$
\underbrace{\begin{bmatrix} 1 & 1 \\ 2 & 1 \end{bmatrix}}_{A}
\begin{bmatrix} m \\ n \end{bmatrix}
=
\begin{bmatrix} 5 \\ 7 \end{bmatrix}
\;\Rightarrow\;
\begin{bmatrix} m \\ n \end{bmatrix} = A^{-1}\mathbf{y},
\qquad
A^{-1} = \frac{1}{\det(A)}\begin{bmatrix} d & -b \\ -c & a \end{bmatrix}
\text{ for } A = \begin{bmatrix} a & b \\ c & d \end{bmatrix}
$$

- $\det(A) = 1\cdot 1 - 1\cdot 2 = -1$, $A^{-1} = \begin{bmatrix} -1 & 1 \\ 2 & -1 \end{bmatrix}$ → $m = 2$, $n = 3$ → $f(x) = 2x + 3$.
- Nokta sayısı bilinmeyen sayısına eşit olduğunda $A$ kare ve tersi alınabilir; gerçekte $N \gg d$ olduğundan $X$ kare değildir ve tam çözüm yoktur → **least squares** gerekir.

![El notu: iki noktadan doğru denklemi](fig/image79.png)

### Derivation of the OLS Estimator

We want to minimize $\lVert \mathbf{y} - X\boldsymbol\beta \rVert$. There are alternative solutions with different assumptions or slightly different results:

- **Ordinary Least Squares (OLS)** minimizes the sum of squared residuals $\lVert \mathbf{y} - X\boldsymbol\beta \rVert^2$ and finds

$$
\hat{\boldsymbol\beta} = (X^T X)^{-1} X^T \mathbf{y} = X^{+}\mathbf{y}
$$

  where $X^{+}$ is the (Moore–Penrose) **pseudo-inverse** of $X$ ($X^TX$ tersinir olduğunda).
- **Maximum Likelihood Estimation:** Noise Gaussian kabul edilirse ($\varepsilon \sim \mathcal{N}(0,\sigma^2)$), likelihood'u maksimize etmek OLS ile **aynı** çözümü verir (Bishop §3.1.1).
- **Gradient Descent:** Kapalı formu hesaplamak pahalıysa (çok büyük $d$) iteratif olarak minimize edilir.

**Matris türetmesi (el notu):**

$$
\begin{aligned}
J(\boldsymbol\theta) &= \lVert \mathbf{y} - X\boldsymbol\theta \rVert^2 = (\mathbf{y} - X\boldsymbol\theta)^T(\mathbf{y} - X\boldsymbol\theta) \\
\frac{\partial J}{\partial \boldsymbol\theta} &= 2(\mathbf{y} - X\boldsymbol\theta)^T \frac{\partial(\mathbf{y} - X\boldsymbol\theta)}{\partial \boldsymbol\theta} = -2(\mathbf{y} - X\boldsymbol\theta)^T X = 0 \\
X^T(\mathbf{y} - X\boldsymbol\theta) &= 0 \;\Rightarrow\; X^T\mathbf{y} = X^T X\boldsymbol\theta \\
\hat{\boldsymbol\theta} &= (X^T X)^{-1} X^T \mathbf{y}
\end{aligned}
$$

- $X^T\mathbf{y} = X^TX\boldsymbol\theta$ denklemlerine **normal equations** denir.

![El notu: OLS türetmesi (notta transpose "+" ile yazılmış)](fig/image80.png)

**Skaler türetme (simple linear regression):**

1. **Model:** $y_i = \beta_0 + \beta_1 x_i + \varepsilon_i$
2. **Amaç:** Hata terimlerinin karelerinin toplamını minimize eden $\beta_0$ ve $\beta_1$ değerlerini bulmak:

$$
S(\beta_0, \beta_1) = \sum_{i=1}^{n} \left[y_i - (\beta_0 + \beta_1 x_i)\right]^2
$$

3. **Hata kareleri toplamını minimize etmek:** $S$'nin $\beta_0$ ve $\beta_1$'e göre kısmi türevlerini alıp sıfıra eşitleriz.
4. **$\beta_0$ için kısmi türev ve çözümü:**

$$
\frac{\partial S}{\partial \beta_0} = -2\sum_{i=1}^{n}\left[y_i - (\beta_0 + \beta_1 x_i)\right] = 0
\;\Rightarrow\;
\sum_{i=1}^{n} y_i = n\beta_0 + \beta_1\sum_{i=1}^{n} x_i
$$

   Her iki tarafı $n$ ile bölelim: $\bar{y} = \beta_0 + \beta_1\bar{x}$, buradan

$$
\beta_0 = \bar{y} - \beta_1\bar{x}
$$

5. **$\beta_1$ için kısmi türev ve çözümü:**

$$
\frac{\partial S}{\partial \beta_1} = -2\sum_{i=1}^{n} x_i\left[y_i - (\beta_0 + \beta_1 x_i)\right] = 0
\;\Rightarrow\;
\sum_{i=1}^{n} x_i y_i = \beta_0\sum_{i=1}^{n} x_i + \beta_1\sum_{i=1}^{n} x_i^2
$$

   Az önce bulduğumuz $\beta_0 = \bar{y} - \beta_1\bar{x}$'i yerine koyup sadeleştirelim:

$$
\begin{aligned}
\sum_{i=1}^{n} x_i y_i &= \bar{y}\sum_{i=1}^{n} x_i - \beta_1\bar{x}\sum_{i=1}^{n} x_i + \beta_1\sum_{i=1}^{n} x_i^2 \\
\sum_{i=1}^{n} x_i y_i - \bar{y}\sum_{i=1}^{n} x_i &= \beta_1\left(\sum_{i=1}^{n} x_i^2 - \bar{x}\sum_{i=1}^{n} x_i\right) \\
\sum_{i=1}^{n} x_i y_i - n\bar{x}\bar{y} &= \beta_1\left(\sum_{i=1}^{n} x_i^2 - n\bar{x}^2\right)
\end{aligned}
$$

6. **$\beta_1$'i bulma:** Toplamları ortalamalar cinsinden ifade edelim: $\sum x_i = n\bar{x}$, $\sum y_i = n\bar{y}$, $\sum x_i y_i = n\overline{xy}$, $\sum x_i^2 = n\overline{x^2}$. Her iki tarafı $n$ ile sadeleştirince:

$$
\overline{xy} - \bar{x}\bar{y} = \beta_1\left(\overline{x^2} - \bar{x}^2\right)
$$

   Bu ifadeler kovaryans ve varyans terimleridir: $\mathrm{Cov}(x,y) = \overline{xy} - \bar{x}\bar{y}$, $\mathrm{Var}(x) = \overline{x^2} - \bar{x}^2$. Dolayısıyla:

$$
\beta_1 = \frac{\mathrm{Cov}(x,y)}{\mathrm{Var}(x)} = \frac{\sum_{i=1}^{n}(x_i-\bar{x})(y_i-\bar{y})}{\sum_{i=1}^{n}(x_i-\bar{x})^2}
$$

```python
>>> from sklearn.linear_model import LinearRegression
>>> reg = LinearRegression()
>>> reg.fit([[0, 0], [1, 1], [2, 2]], [0, 1, 2])
LinearRegression()
>>> reg.coef_
array([0.5, 0.5])
>>> reg.intercept_
0.0
```

> Kaynak: [1.1. Linear Models — Ordinary Least Squares](https://scikit-learn.org/stable/modules/linear_model.html#ordinary-least-squares) — scikit-learn 1.10 User Guide

```python
from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split

X, y = load_diabetes(return_X_y=True)
X = X[:, [2]]  # Use only one feature
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=20, shuffle=False)

from sklearn.linear_model import LinearRegression

regressor = LinearRegression().fit(X_train, y_train)

from sklearn.metrics import mean_squared_error, r2_score

y_pred = regressor.predict(X_test)

print(f"Mean squared error: {mean_squared_error(y_test, y_pred):.2f}")
print(f"Coefficient of determination: {r2_score(y_test, y_pred):.2f}")
```

```text
Mean squared error: 2548.07
Coefficient of determination: 0.47
```

> Kaynak: [Ordinary Least Squares and Ridge Regression](https://scikit-learn.org/stable/auto_examples/linear_model/plot_ols_ridge.html) — scikit-learn 1.10 example gallery (ilk üç hücre birleştirildi)

### Polynomial Regression

- Certain use cases require more complex functions than a line (1D) or plane (2D), etc.
- We can add power terms of $x$ ($x^2, x^3, \dots$) **as new features** and model it as multiple linear regression. Yani $\phi(x) = (1, x, x^2, \dots, x^M)$ basis function'ları ile design matrix kurulur ve aynı OLS çözümü kullanılır.

```python
>>> from sklearn.preprocessing import PolynomialFeatures
>>> from sklearn.linear_model import LinearRegression
>>> from sklearn.pipeline import Pipeline
>>> import numpy as np
>>> model = Pipeline([('poly', PolynomialFeatures(degree=3)),
...                   ('linear', LinearRegression(fit_intercept=False))])
>>> # fit to an order-3 polynomial data
>>> x = np.arange(5)
>>> y = 3 - 2 * x + x ** 2 - x ** 3
>>> model = model.fit(x[:, np.newaxis], y)
>>> model.named_steps['linear'].coef_
array([ 3., -2.,  1., -1.])
```

> Kaynak: [1.1. Linear Models — Polynomial regression](https://scikit-learn.org/stable/modules/linear_model.html) — scikit-learn 1.10 User Guide ("Polynomial regression: extending linear models with basis functions")

### Over Fitting

- Overfitting occurs when a model is too complex relative to the amount of data or the underlying pattern. In polynomial regression, higher-degree polynomials can lead to overfitting if the model starts fitting the **noise** in the data instead of the true relationship (ör. 10 nokta için $M = 9$: polinom her noktadan geçer, training error 0 ama arada çılgınca salınır).
- More data can help mitigate overfitting (aynı $M=9$ polinom 100 noktayla çok daha düzgün olur), but finding the right balance of model complexity (optimal degree $M$) is crucial for good performance on unseen test data.

![Aynı 10 noktaya M = 0, 1, 3, 9 dereceli polinom fit'leri (kırmızı); yeşil eğri veriyi üreten gerçek fonksiyon sin(2πx).](fig/book_prml_fig1_4.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 1.4 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figürde $M = 0$ ve $M = 1$ underfit (sabit / doğru, sinüsü yakalayamıyor), $M = 3$ gerçek fonksiyona çok yakın, $M = 9$ ise 10 noktanın hepsinden geçiyor ama aralarda çılgınca salınıyor — yukarıdaki "$M = 9$" örneğinin ta kendisi.

![Polinom derecesi M'ye göre training ve test RMS error.](fig/book_prml_fig1_5.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 1.5 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figürde training error (mavi) $M$ arttıkça monoton düşüyor ve $M = 9$'da sıfıra iniyor; test error (kırmızı) ise $3 \le M \le 8$ aralığında düşük kalıp $M = 9$'da fırlıyor. Optimal $M$ training error'a değil test (validation) error'a bakılarak seçilir.

```python
def true_fun(X):
    return np.cos(1.5 * np.pi * X)


np.random.seed(0)

n_samples = 30
degrees = [1, 4, 15]

X = np.sort(np.random.rand(n_samples))
y = true_fun(X) + np.random.randn(n_samples) * 0.1

plt.figure(figsize=(14, 5))
for i in range(len(degrees)):
    ax = plt.subplot(1, len(degrees), i + 1)
    plt.setp(ax, xticks=(), yticks=())

    polynomial_features = PolynomialFeatures(degree=degrees[i], include_bias=False)
    # Avoid truncating small singular values (tol is used as cond in lstsq since v1.9)
    linear_regression = LinearRegression(tol=np.finfo(float).eps)
    pipeline = Pipeline(
        [
            ("polynomial_features", polynomial_features),
            ("linear_regression", linear_regression),
        ]
    )
    pipeline.fit(X[:, np.newaxis], y)

    # Evaluate the models using crossvalidation
    scores = cross_val_score(
        pipeline, X[:, np.newaxis], y, scoring="neg_mean_squared_error", cv=10
    )
    # ... (çizim satırları kısaltıldı)
```

> Kaynak: [Underfitting vs. Overfitting](https://scikit-learn.org/stable/auto_examples/model_selection/plot_underfitting_overfitting.html) — scikit-learn 1.10 example gallery (import satırları ve çizim kısmı kısaltılmıştır; uyarlanmıştır). Degree 1 underfit, degree 4 iyi, degree 15 overfit.

### Regularization

Cost function for **Ridge Regression (L2 regularization)** — the regularization term is added to the ordinary least squares (sum-of-squares) cost function:

$$
\tilde{E}(\mathbf{w}) = \frac{1}{2}\sum_{n=1}^{N}\left(y(x_n, \mathbf{w}) - t_n\right)^2 + \frac{\lambda}{2}\lVert \mathbf{w} \rVert^2
$$

- $t_n$: gerçek hedef değer, $y(x_n,\mathbf{w})$: modelin tahmini, $\lambda$: regularization coefficient, $\lVert\mathbf{w}\rVert^2 = \mathbf{w}^T\mathbf{w} = w_0^2 + w_1^2 + \dots + w_M^2$ (pratikte $w_0$ genellikle cezalandırılmaz).
- Kapalı form çözümü: $\hat{\mathbf{w}} = (\lambda I + X^TX)^{-1}X^T\mathbf{t}$ — $\lambda I$ eklemek $X^TX$'i her zaman tersinir yapar (multicollinearity'ye iyi gelmesinin sebebi).

| | **Ridge (L2)** | **Lasso (L1)** |
|---|---|---|
| Ceza terimi | $\lambda\sum_j w_j^2$ | $\lambda\sum_j \lvert w_j\rvert$ |
| Weight'lere etkisi | Shrinks the weights but does **not** set any to zero | Tends to set some weights **exactly to zero** |
| Sonuç | Tüm feature'lar kalır | **Sparse** model (feature selection) |
| Kapalı form | Var | Yok (coordinate descent) |

![Lasso (sol) ve Ridge (sağ) için tahmin geometrisi: kırmızı elipsler error contour'ları, mavi bölgeler constraint bölgesi.](fig/book_esl_fig3_11.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 3.11 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figür, tablodaki "Lasso tam sıfır yapar, Ridge yapmaz" satırının nedenini gösteriyor. Regularized çözüm, OLS çözümü $\hat\beta$ etrafındaki error elipslerinin constraint bölgesine ilk değdiği nokta. Lasso'nun bölgesi $|\beta_1| + |\beta_2| \le t$ bir elmas: köşeleri eksenlerin üzerinde olduğu için elips çoğu zaman bir köşeye değer ve orada $\beta_1 = 0$ olur. Ridge'in bölgesi $\beta_1^2 + \beta_2^2 \le t^2$ bir daire: köşesi yok, temas noktasında katsayılar küçülür ama genelde sıfır olmaz.

![Regularization: ln λ = −∞, ln λ = −18, ln λ = 0 (M = 9)](fig/image88.png)

- **Too small $\lambda$:** When $\lambda \to 0$ ($\ln\lambda = -\infty$), the regularization term has no effect and the model overfits the training data. The $M=9$ polynomial (red line) is too complex and fits the noise (left plot).
- **Moderate $\lambda$:** When $\lambda$ has a moderate value ($\ln\lambda = -18$), the model strikes a balance between fitting the data well and controlling the size of the weights. This results in a smoother polynomial that generalizes better to unseen data.
- **Large $\lambda$:** ($\ln\lambda = 0$) The regularization is too strong and the model becomes overly simplistic. The polynomial underfits the data and fails to capture the important patterns, as seen in the almost flat line.

```python
>>> from sklearn.linear_model import Ridge
>>> reg = Ridge(alpha=.5)
>>> reg.fit([[0, 0], [0, 0], [1, 1]], [0, .1, 1])
Ridge(alpha=0.5)
>>> reg.coef_
array([0.34545455, 0.34545455])
>>> reg.intercept_
np.float64(0.13636)
```

> Kaynak: [1.1.2. Ridge regression and classification](https://scikit-learn.org/stable/modules/linear_model.html#ridge-regression-and-classification) — scikit-learn 1.10 User Guide. scikit-learn'de $\lambda$'nın adı `alpha`; Ridge amacı `||y - Xw||^2_2 + alpha * ||w||^2_2`.

```python
>>> import numpy as np
>>> from sklearn.linear_model import RidgeCV
>>> reg = RidgeCV(alphas=np.logspace(-6, 6, 13))
>>> reg.fit([[0, 0], [0, 0.1], [1, 1]], [0, -0.1, 1])
RidgeCV(alphas=array([1.e-06, 1.e-05, 1.e-04, 1.e-03, 1.e-02, 1.e-01, 1.e+00, 1.e+01,
      1.e+02, 1.e+03, 1.e+04, 1.e+05, 1.e+06]))
>>> reg.alpha_
np.float64(0.1)
```

> Kaynak: [Setting the regularization parameter: leave-one-out Cross-Validation](https://scikit-learn.org/stable/modules/linear_model.html#setting-the-regularization-parameter-leave-one-out-cross-validation) — scikit-learn 1.10 User Guide

```python
>>> from sklearn import linear_model
>>> clf = linear_model.Lasso(alpha=0.1)
>>> clf.fit([[0,0], [1, 1], [2, 2]], [0, 1, 2])
Lasso(alpha=0.1)
>>> print(clf.coef_)
[0.85 0.  ]
>>> print(clf.intercept_)
0.15
```

> Kaynak: [Lasso](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Lasso.html) — scikit-learn 1.10 API, Examples. Amaç: `(1 / (2 * n_samples)) * ||y - Xw||^2_2 + alpha * ||w||_1`. İki özdeş feature'dan birinin katsayısı tam **0** oldu — sparsity'nin canlı örneği.

### Bias – Variance Illustration

- **Bias** measures how far off the model's **average prediction** (averaged over all possible training sets) is from the actual values.
- **Variance** measures how much the predictions fluctuate for different training sets around their mean prediction.

$$
\text{expected loss} = (\text{bias})^2 + \text{variance} + \text{noise}
$$

$$
(\text{bias})^2 = \mathbb{E}_x\left[\left(\mathbb{E}_D[y(x;D)] - h(x)\right)^2\right],
\qquad
\text{variance} = \mathbb{E}_x\,\mathbb{E}_D\left[\left(y(x;D) - \mathbb{E}_D[y(x;D)]\right)^2\right]
$$

- $D$: training set, $y(x;D)$: o set ile eğitilmiş modelin tahmini, $h(x)$: gerçek (optimal) fonksiyon (Bishop §3.2).

### Bias – Variance with Regularization

- Regularization helps manage the bias–variance tradeoff by controlling model complexity using the regularization coefficient $\lambda$.
- **High regularization (large $\lambda$):**
  - Low variance, high bias: the model becomes simpler and smoother but may underfit (e.g., $\ln\lambda = 2.6$).
- **Low regularization (small $\lambda$):**
  - High variance, low bias: the model fits the data too closely, leading to overfitting and sensitivity to noise (e.g., $\ln\lambda = -2.4$).
- **Optimal regularization:**
  - Balanced bias and variance: a moderate $\lambda$ gives a good tradeoff, capturing the true pattern without overfitting (e.g., $\ln\lambda = -0.31$).

![Üç farklı ln λ için: solda 20 ayrı veri setine yapılan fit'ler, sağda 100 fit'in ortalaması (kırmızı) ve gerçek fonksiyon (yeşil).](fig/book_prml_fig3_5.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 3.5 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figür yukarıdaki üç maddenin görseli (her veri seti $N = 25$ nokta, model 24 Gaussian basis function). Üst satır ($\ln\lambda = 2.6$): sol paneldeki fit'ler birbirine çok benziyor (low variance) ama sağdaki ortalama sinüsten uzak (high bias). Alt satır ($\ln\lambda = -2.4$): ortalama sinüse neredeyse oturuyor (low bias) ama tek tek fit'ler çok dağınık (high variance). Orta satır ($\ln\lambda = -0.31$) dengeyi gösteriyor.

### The Bias Variance Tradeoff

![(bias)², variance, toplamları ve test error vs ln λ](fig/image89.png)

The minimum value of $(\text{bias})^2 + \text{variance}$ is around $\ln\lambda \approx -0.31$ in this plot. This is close to the value that gives the minimum error on the test data.

### Logistic Regression

- **S-curve:** Logistic regression applies a logistic (sigmoid) function, which ensures that the predicted values are always between 0 and 1.
- **Better fit for binary outcomes:** The S-curve transforms predictions into probabilities that can be interpreted as belonging to class 0 or 1 (linear regression ise 0–1 aralığının dışına taşar).

![Logistic regression S-curve](fig/image90.png)

**Logit (log-odds):**

$$
\operatorname{logit}(p) = \ln\left(\frac{p}{1-p}\right)
$$

$$
\log\left(\frac{P(y=1)}{1-P(y=1)}\right) = \beta_0 + \beta_1 x_1 + \dots + \beta_n x_n
\;\Longleftrightarrow\;
P(y=1) = \frac{1}{1+e^{-(\beta_0 + \beta_1 x_1 + \dots + \beta_n x_n)}}
$$

- $p/(1-p)$: **odds**. Log-odds girdilerin linear fonksiyonudur; sigmoid bu linear skoru olasılığa çevirir.
- $\beta_j$ yorumu: $x_j$ bir birim artınca log-odds $\beta_j$ kadar artar (odds $e^{\beta_j}$ katına çıkar).
- Parametreler OLS ile değil, **maximum likelihood** (log-loss / cross-entropy minimizasyonu) ile bulunur; kapalı form yoktur, iteratif çözülür.

```python
>>> from sklearn.datasets import load_iris
>>> from sklearn.linear_model import LogisticRegression
>>> X, y = load_iris(return_X_y=True)
>>> clf = LogisticRegression(solver="newton-cholesky").fit(X, y)
>>> clf.predict(X[:2, :])
array([0, 0])
>>> clf.predict_proba(X[:2, :])
array([[9.81...e-01, 1.8...e-02, 1...e-08],
       [9.71...e-01, 2.8...e-02, 3...e-08]])
>>> clf.score(X, y)
0.98
```

> Kaynak: [LogisticRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) — scikit-learn 1.10 API, Examples (varsayılan olarak L2 penalty uygular; `C` = $1/\lambda$)

### Correlation

- Korelasyon katsayısı ($r$ veya $\rho$) iki değişken arasındaki **doğrusal** ilişkinin yönünü ve gücünü gösterir; $-1 \le \rho \le 1$.
- $r$ değerleri:
  - **Güçlü ilişki:** $r = 0.9$ (pozitif) veya $r = -0.9$ (negatif) anlamlı bir doğrusal ilişki gösterir.
  - **Zayıf ilişki:** $r = 0.3$ veya $r = -0.3$, daha zayıf ve dağınık bir ilişkiyi gösterir.
  - **İlişki yok:** $r = 0$, iki değişken arasında hiçbir **doğrusal** ilişki olmadığını belirtir (non-linear ilişki yine de olabilir, ör. $y = x^2$).

$$
\rho = \frac{\sum_{i=1}^{N}(x_i-\bar{x})(y_i-\bar{y})}{\sqrt{\sum_{i=1}^{N}(x_i-\bar{x})^2\,\sum_{i=1}^{N}(y_i-\bar{y})^2}}
$$

- Simple linear regression ile bağlantı: $\beta_1 = r\,\dfrac{s_y}{s_x}$.

**t-test formülü:** Korelasyonun anlamlı olup olmadığını ($H_0: \rho = 0$) test etmek için:

$$
t = \frac{r}{\sqrt{\dfrac{1-r^2}{n-2}}}, \qquad \text{df} = n-2
$$

Eğer $t$ değeri anlamlıysa ($\lvert t\rvert > t_{\alpha/2}$), iki değişken arasında anlamlı bir doğrusal ilişki vardır.

![t-test örneği: r = 0.886, n = 8](fig/image94.png)

- **Örnek:** $r = 0.886$, $n = 8$ → $t = \dfrac{0.886}{\sqrt{(1-0.886^2)/6}} \approx 4.68$.
- $\text{df} = 6$, $\alpha = 0.05$ (iki taraflı, her kuyruk $0.025$) → kritik değer $t_{0.025} = \pm 2.4469$.
- $4.68 > 2.4469$ → **Reject $H_0$**: %5 anlamlılık düzeyinde doğrusal ilişki olduğuna dair kanıt var.

### SST, SSE, and SSR

![SST, SSE, SSR geometrisi](fig/image95.png)

- **SST (Total Sum of Squares):** $\text{SST} = \sum (y_i - \bar{y})^2$. Bağımlı değişkendeki toplam varyasyonu temsil eder, yani tüm gözlemlerin ortalamadan ne kadar saptığını gösterir.
- **SSE (Sum of Squares Error):** $\text{SSE} = \sum (y_i - \hat{y}_i)^2$. Gözlemlerle modelin tahmin ettiği değerler arasındaki hatayı gösterir: açıklanamamış varyasyon, modelin yakalayamadığı kısım.
- **SSR (Sum of Squares Regression):** $\text{SSR} = \sum (\hat{y}_i - \bar{y})^2$. Model tarafından açıklanan varyasyonu temsil eder; bağımsız ve bağımlı değişken arasındaki ilişkiye dayalıdır.

### $R^2$ ve Açıklanan Varyasyon

- $\text{SST} = \text{SSR} + \text{SSE}$: toplam varyasyon, açıklanan (SSR) ve açıklanamayan (SSE) varyasyonlara ayrılır (intercept'li OLS fit'i için).
- **$R^2$ (Coefficient of Determination):**

$$
R^2 = \frac{\text{SSR}}{\text{SST}} = 1 - \frac{\text{SSE}}{\text{SST}}
$$

- Modelin bağımlı değişkendeki varyasyonu ne kadar iyi açıkladığını gösterir. Intercept'li OLS'te training verisi üzerinde $0 \le R^2 \le 1$; 1'e ne kadar yakınsa model o kadar iyi açıklar. Simple linear regression'da $R^2 = r^2$.
- Dikkat: test verisinde (veya intercept'siz modelde) $R^2$ **negatif** olabilir — scikit-learn'ün `r2_score`'u $1 - \text{SSE}/\text{SST}$ tanımını kullanır.

### Sık yapılan hatalar / sınav tuzakları

- Logistic regression formülü $z/(1+z)$ değil, $1/(1+e^{-z})$; adında "regression" olsa da **classification** modelidir.
- Polynomial regression weight'lere göre **linear**'dır; bu yüzden OLS ile çözülür.
- Ridge weight'leri sıfıra **yaklaştırır**, Lasso tam **sıfır** yapar.
- $\lambda$ küçük → overfit (high variance); $\lambda$ büyük → underfit (high bias). Grafiklerde eksen genelde $\ln\lambda$'dır, $\lambda$ değil.
- Regularization'dan önce feature'ları scale et (ceza tüm weight'lere eşit uygulanır).
- $r = 0$ "ilişki yok" değil, "**doğrusal** ilişki yok" demektir; korelasyon nedensellik değildir.
- $R^2$ feature ekledikçe training'de asla azalmaz → model karşılaştırmada adjusted $R^2$ veya validation kullan.

### Endüstride

- `sklearn.linear_model`: `LinearRegression`, `Ridge`/`RidgeCV`, `Lasso`/`LassoCV`, `ElasticNet`, `LogisticRegression`; `PolynomialFeatures` + `Pipeline`.
- İstatistiksel çıkarım (p-value, confidence interval, t-test) için `statsmodels` (`OLS`, `Logit`) daha uygundur.
- Büyük veride SGD tabanlı çözüm (`SGDRegressor`), Spark MLlib `LinearRegression`; logistic regression CTR tahmini, kredi skorlama gibi yorumlanabilirlik gereken yerlerde hâlâ standart baseline.

### Kaynaklar

- Bishop, C. M. (2006). *Pattern Recognition and Machine Learning*. Springer — §1.1 (polynomial curve fitting, regularization; Fig. 1.4, 1.5, 1.7), §3.1 (linear basis function models, least squares = ML), §3.2 (bias–variance decomposition; Fig. 3.5–3.6), §4.3.2 (logistic regression). [Açık erişim PDF sayfası](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)
- Hastie, Tibshirani, Friedman — *ESL*, §3.2 (least squares), §3.4 (Ridge, Lasso), §4.4 (logistic regression). [Açık erişim](https://hastie.su.domains/ElemStatLearn/)
- Tibshirani, R. (1996). Regression Shrinkage and Selection via the Lasso. *JRSS-B*, 58(1). [DOI 10.1111/j.2517-6161.1996.tb02080.x](https://doi.org/10.1111/j.2517-6161.1996.tb02080.x)
- Hoerl, A. E., Kennard, R. W. (1970). Ridge Regression: Biased Estimation for Nonorthogonal Problems. *Technometrics*, 12(1). [DOI 10.1080/00401706.1970.10488634](https://doi.org/10.1080/00401706.1970.10488634)
- scikit-learn User Guide: [Linear Models](https://scikit-learn.org/stable/modules/linear_model.html), [Underfitting vs. Overfitting](https://scikit-learn.org/stable/auto_examples/model_selection/plot_underfitting_overfitting.html)

## Week 6 — Bayesian Approaches

**Bu bölümde:**

- Bayes theorem: posterior, likelihood, prior, evidence; mahkeme ve kanser testi örnekleri
- Bayesian decision (MAP kuralı), Bayes classifier ve Bayes error rate
- Classification paradigms (discriminative vs generative) ve inference ile decision'ı neden ayırırız
- Naive Bayes: conditional independence, türetme, PlayTennis örneği
- Text classification: Bernoulli vs Multinomial document model, log-probability ve Laplace smoothing

### Bayes Theorem

$$
\underbrace{P(B_j \mid A)}_{\text{posterior}} = \frac{\overbrace{P(A \mid B_j)}^{\text{likelihood}}\;\overbrace{P(B_j)}^{\text{prior}}}{\underbrace{\sum_{i=1}^{n} P(A \mid B_i)\,P(B_i)}_{\text{evidence (marginalization)}}}
$$

- **Posterior** $P(B_j \mid A)$: $A$'yı gözlemledikten sonra $B_j$'ye olan inancımız.
- **Likelihood** $P(A \mid B_j)$: $B_j$ doğruysa $A$'yı görme olasılığı.
- **Prior** $P(B_j)$: hiçbir şey gözlemlemeden önceki inancımız.
- **Evidence** $P(A) = \sum_i P(A \mid B_i)P(B_i)$: total probability ile bulunur; tüm sınıflar için aynı olduğu için normalizasyon sabitidir.

Classification diliyle:

$$
p(C \mid X) = \frac{p(X \mid C)\,p(C)}{p(X)}
$$

- $p(X \mid C)$: **class conditional probability** (likelihood), $p(C)$: prior.

**Örnek 1 — Mahkeme:** Sanıkların %15'i masum, %85'i suçlu. Masumların %20'si mahkûm oluyor, suçluların %82'si mahkûm oluyor. Mahkûm olan birinin masum olma olasılığı:

$$
P(\text{innocent} \mid \text{convicted}) = \frac{P(\text{convicted} \cap \text{innocent})}{P(\text{convicted} \cap \text{innocent}) + P(\text{convicted} \cap \text{guilty})} = \frac{(0.20)(0.15)}{(0.20)(0.15) + (0.85)(0.82)} \approx 0.0413
$$

**Örnek 2 — Kanser testi:** Hastalık oranı %4 (prior). Test hastaların %79'unda pozitif (TP oranı), sağlıklıların %5'inde pozitif (false positive oranı).

$$
P(\text{cancer} \mid +) = \frac{\text{true positives}}{\text{true positives} + \text{false positives}} = \frac{(0.04)(0.79)}{(0.04)(0.79) + (0.96)(0.05)} \approx 0.397
$$

- Bunu şöyle düşün: test oldukça iyi olsa da hastalık nadir olduğu için pozitiflerin çoğu sağlıklı insanlardan geliyor (prior'ın gücü — **base rate fallacy**).

![Mahkeme ve kanser testi olasılık ağaçları](fig/image97.png)

- Not: figürde "NO, does not have the cancer → Positive Test" dalı "True Positive" diye etiketlenmiş; doğrusu **False Positive**'tir (hesap ona göre doğru yapılmış).

### Bayesian Decision

- Consider classifying a certain account as **Social Bot ($C_1$)** or **Human ($C_2$)** based on its features $x$. We are interested in $P(C_i \mid x)$: how likely is it to be a bot or not given its features?
- If you have **not** seen $x$ but still have to decide on its class, Bayesian decision theory says that we should decide by the **prior** probabilities of the classes:
  - Choose $C_1$ if $P(C_1) > P(C_2)$, else $C_2$.
- If we have some information, such as the average number of daily tweets:
  - Choose $C_1$ if $P(C_1 \mid \text{Tweet} > 1000) > P(C_2 \mid \text{Tweet} > 1000)$, else $C_2$.

**Bayesian decision:** You minimize the number of misclassifications if you choose the class that has the **maximum posterior probability**.

- **Goal:** To minimize misclassifications, choose the class with the highest posterior probability given the observation $X = x$. This is the **Maximum A Posteriori (MAP)** decision rule.
- **Decision rule:**
  - If $P(C_1 \mid X=x) > P(C_2 \mid X=x)$, assign $x$ to class $C_1$.
  - Otherwise, assign $x$ to class $C_2$.
  - This rule ensures we assign $x$ to the class with the highest probability given the evidence $X=x$.
- **Using Bayes' theorem:** Since calculating $P(C_i \mid X=x)$ directly can be complex, we rewrite it:

$$
P(C_1 \mid X=x) = \frac{P(X=x \mid C_1)\,P(C_1)}{P(X=x)}
$$

  - Given that $P(X=x)$ is common to both classes, we can simplify the comparison:
    - Choose $C_1$ if $P(X=x \mid C_1)\,P(C_1) > P(X=x \mid C_2)\,P(C_2)$
    - Choose $C_2$ otherwise.
- **Simplification:**
  - Calculating $P(X=x \mid C_i)$ (the likelihood) and $P(C_i)$ (the prior) is often easier than directly finding $P(C_i \mid X=x)$.
  - This simplification reduces computational complexity in real-world applications.

### Bayes Error

- **Bayes classifier:** Assigns an input vector $\mathbf{x}$ to the class with the highest posterior probability: it selects the class $C_k$ with the highest $P(C_k \mid X = \mathbf{x})$, minimizing the probability of misclassification.
- **Bayes error rate:**
  - The error rate of the Bayes classifier; the **lowest possible** error rate that can be achieved for a given problem.
  - It represents the probability of misclassification even when we make optimal decisions based on the available information (sınıflar örtüştüğü sürece sıfır olamaz — **irreducible error**).
- **Formula:**

$$
E_{\text{Bayes}} = 1 - \sum_{k=1}^{K}\int_{\mathcal{R}_k} P(c_k)\,p(\mathbf{x} \mid c_k)\,d\mathbf{x}
$$

  - $P(c_k)$: prior probability of class $c_k$.
  - $p(\mathbf{x} \mid c_k)$: likelihood of observing $\mathbf{x}$ given it belongs to class $c_k$.
  - $\mathcal{R}_k$: Bayes classifier'ın $c_k$'yı seçtiği **decision region**. The sum of integrals is the probability of **correct** classification; 1 eksi bu değer error rate'tir.
- **Achievability and complexity:**
  - The Bayes error is the lowest possible classification error — a theoretical benchmark for any classifier.
  - However, computing it is challenging: it requires (multi-dimensional) integrals over probability distributions that are usually unknown or hard to estimate accurately.

![Likelihoods, likelihood × prior ve posterior'lar; decision boundary](fig/image102.png)

- Üst: class conditional $p(x \mid C_1)$, $p(x \mid C_2)$. Orta: prior ile çarpılmış hâlleri — $P(C_1)$ büyük olduğu için decision boundary sağa kayar. Alt: posterior'lar; boundary $P(C_1 \mid x) = P(C_2 \mid x)$ olan noktadır.

![İki sınıfın joint olasılıkları p(x, C1), p(x, C2), karar sınırı x̂ ve hata bölgeleri (kırmızı, yeşil, mavi).](fig/book_prml_fig1_24.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 1.24 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figür, Bayes error formülündeki integrallerin alan olarak hâli. $\hat{x}$'in solu $\mathcal{R}_1$, sağı $\mathcal{R}_2$. Yeşil + kırmızı alan $\mathcal{R}_1$'e düşen $C_2$ noktaları, mavi alan $\mathcal{R}_2$'ye düşen $C_1$ noktaları, yani toplam hata. Sınırı kaydırınca yeşil + mavi sabit kalır, sadece kırmızı alan değişir. Sınır iki eğrinin kesiştiği $x_0$'a çekilince kırmızı alan yok olur; geriye kalan yeşil + mavi alan Bayes error'dur (en yüksek posterior'ı seçme kuralı).

### Classification Paradigms

![Discriminative vs Generative](fig/image103.png)

- **Discriminative** modeller doğrudan $P(C \mid \mathbf{x})$'i (ya da sadece decision boundary'yi) öğrenir — ör. logistic regression, SVM, neural networks.
- **Generative** modeller her sınıfın dağılımını, yani $p(\mathbf{x} \mid C)$ ve $P(C)$'yi öğrenir, posterior'ı Bayes ile hesaplar — ör. Naive Bayes, Gaussian discriminant analysis. Yeni veri üretebilirler ama daha çok varsayım yaparlar.
- Bishop üç yaklaşımı ayırır: (a) generative model, (b) discriminative posterior model, (c) doğrudan **discriminant function** (olasılık vermeden direkt sınıf; ör. klasik SVM).

### Why Separate Inference and Decision

Inference = posterior $P(C_k \mid \mathbf{x})$'i öğrenmek; decision = bu posterior'la hangi sınıfı seçeceğimize karar vermek.

1. **Reject option:**
   - Posterior probabilities allow us to set a rejection criterion that minimizes misclassification rates (or expected loss) by rejecting uncertain data points (ör. $\max_k P(C_k \mid \mathbf{x}) < \theta$ ise karar verme, insana bırak).
   - Helpful when we want to avoid making decisions on uncertain or ambiguous cases.
2. **Combining models:**
   - When tackling complex problems, we may divide them into smaller, manageable subproblems.
   - For example, blood tests, X-rays and other diagnostic models may each provide partial insights.
   - By combining models that produce posterior probabilities for each class, we can aggregate outputs based on probabilistic rules (ör. conditional independence varsayımıyla çarparak), enhancing decision quality.
3. **Minimizing risk (adaptive loss matrix):**
   - A loss matrix, representing the costs of each type of misclassification, might change over time.
   - If we rely solely on a discriminant function (direct classification), any change in the loss matrix requires retraining the model.
   - With probability estimates, we can adapt decisions to an updated loss matrix **without retraining**: $\hat{k} = \arg\min_j \sum_k L_{kj}\,P(C_k \mid \mathbf{x})$.

### Bayes Classifier

Görevimiz, belirli özelliklerle tanımlanmış $\mathbf{x}$ verisini sınıflandırmaktır. Bu özellikler bir liste ile gösterilebilir: $\mathbf{x} = [a_1, \dots, a_n]$. Bayes teoremi, en yüksek posterior olasılığı sağlayan sınıfı seçmemiz gerektiğini söyler.

Bayes teoremi, gözlemlenen $X$ verisi verildiğinde sınıf $C_i$'nin olasılığını hesaplamamızı sağlar:

$$
P(C_i \mid X) = \frac{P(X \mid C_i)\,P(C_i)}{P(X)} \;\propto\; P(X \mid C_i)\,P(C_i)
$$

Burada $X$ gözlemlenen veri, $C_i$ sınıfımızdır. Payda $P(X)$ tüm sınıflar için aynı olduğundan karşılaştırmada atılabilir. Bayes sınıflandırıcı her sınıf için bu değeri hesaplar ve en yüksek değeri veren sınıfı seçer:

$$
C = \arg\max_{j} P(X \mid C_j)\,P(C_j)
$$

Bu yöntemle, gözlemlenen veriye ($X$) en yüksek posterior olasılığı veren sınıfı ($C_j$) seçmiş oluruz.

### Naive Bayes Classifier

- Bayes sınıflandırıcısının doğru çalışabilmesi için her sınıf için **çok fazla veri** gerekir: her sınıf için yaklaşık $O(|A|^n)$ parametre tahmin edilmelidir ($|A|$: bir attribute'un alabileceği değer sayısı, $n$: attribute sayısı):

$$
P(a_1, a_2, \dots, a_n \mid C_j)
$$

- **Naive Bayesian approach:** Attribute değerlerinin, sınıf verildiğinde **koşullu bağımsız (conditionally independent)** olduğu varsayılır. Bu varsayımla olasılık sadeleşir:

$$
P(a_1, a_2, \dots, a_n \mid C_j) = \prod_{i} P(a_i \mid C_j)
$$

- **Naive Bayes classifier:** En yüksek olasılığı sağlayan sınıfı bulmak için:

$$
C_{NB} = \arg\max_{C_j \in C} P(C_j)\prod_{i} P(a_i \mid C_j)
$$

- Parametre sayısı $O(|A|^n)$'den $O(n\,|A|)$'ya iner.

### Independence

- Eğer $P(X,Y) = P(X)\,P(Y)$ ise $X$ ve $Y$ rastgele değişkenleri **bağımsızdır**.
- $P(X,Y) = P(X \mid Y)\,P(Y)$ tanımı nedeniyle eşdeğer tanım $P(X \mid Y) = P(X)$'tir. Yani $Y$, $X$'in olasılığı hakkındaki inancımı değiştirecek ekstra bilgi vermez.
- **Conditional independence:** $P(X,Y \mid C) = P(X \mid C)\,P(Y \mid C)$ ⇔ $P(X \mid Y, C) = P(X \mid C)$ — sınıf bilindiğinde $Y$, $X$ hakkında yeni bilgi vermez.
- Bağımsızlık ve koşullu bağımsızlık önemlidir, çünkü gerekli parametre sayısını ciddi şekilde azaltır ve hesaplama süresini kısaltır. Örneğin iki rastgele değişken $A$ ve $B$'nin ortak dağılımını tahmin etmeyi düşünün:
  - Her birinin 10 olası sonucu varsa: $10 \times 10 = 100$ ile $10 + 10 = 20$ karşılaştırması
  - Her birinin 100 olası sonucu varsa: $100^2 = 10{,}000$ ile $100 + 100 = 200$ karşılaştırması

### Naive Bayes Classifier — Derivation

Koşullu olasılık tanımının (**chain rule**) tekrarlanan uygulamasını kullanalım:

$$
\begin{aligned}
P(f_4, f_3, f_2, f_1 \mid C) &= P(f_4 \mid f_3, f_2, f_1, C)\,P(f_3, f_2, f_1 \mid C) \\
&= P(f_4 \mid f_3, f_2, f_1, C)\,P(f_3 \mid f_2, f_1, C)\,P(f_2, f_1 \mid C) \\
&= P(f_4 \mid f_3, f_2, f_1, C)\,P(f_3 \mid f_2, f_1, C)\,P(f_2 \mid f_1, C)\,P(f_1 \mid C)
\end{aligned}
$$

Tüm $f_i$'lerin, sınıf verildiğinde diğer $f_j$'lerden koşullu olarak bağımsız olduğunu varsayalım: $P(f_i \mid f_j, C) = P(f_i \mid C)$. Bu durumda:

$$
P(f_4, f_3, f_2, f_1 \mid C) = P(f_4 \mid C)\,P(f_3 \mid C)\,P(f_2 \mid C)\,P(f_1 \mid C) = \prod_{j} P(f_j \mid C)
$$

### Example from Mitchell — PlayTennis

(Veri tablosu Mitchell Bölüm 3, Table 3.2; Naive Bayes örneği Mitchell §6.9.1.)

| Day | Outlook | Temperature | Humidity | Wind | PlayTennis |
|---|---|---|---|---|---|
| D1 | Sunny | Hot | High | Weak | No |
| D2 | Sunny | Hot | High | Strong | No |
| D3 | Overcast | Hot | High | Weak | Yes |
| D4 | Rain | Mild | High | Weak | Yes |
| D5 | Rain | Cool | Normal | Weak | Yes |
| D6 | Rain | Cool | Normal | Strong | No |
| D7 | Overcast | Cool | Normal | Strong | Yes |
| D8 | Sunny | Mild | High | Weak | No |
| D9 | Sunny | Cool | Normal | Weak | Yes |
| D10 | Rain | Mild | Normal | Weak | Yes |
| D11 | Sunny | Mild | Normal | Strong | Yes |
| D12 | Overcast | Mild | High | Strong | Yes |
| D13 | Overcast | Hot | Normal | Weak | Yes |
| D14 | Rain | Mild | High | Strong | No |

Yeni örnek: $X = \langle \text{Outlook}=\text{Sunny}, \text{Temp}=\text{Cool}, \text{Humidity}=\text{High}, \text{Wind}=\text{Strong}\rangle$.

- **Calculate priors:**
  - $P(\text{Yes}) = 9/14 \approx 0.64$
  - $P(\text{No}) = 5/14 \approx 0.36$
- **Calculate conditional probabilities** for each attribute given the class. For example, for Wind = Strong:
  - $P(\text{Wind}=\text{Strong} \mid \text{Yes}) = 3/9 \approx 0.33$
  - $P(\text{Wind}=\text{Strong} \mid \text{No}) = 3/5 = 0.60$
- **Likelihood estimation:** Multiply the conditional probabilities of the attributes:

$$
P(X \mid \text{Yes}) = \underbrace{\tfrac{2}{9}}_{\text{Sunny}}\cdot\underbrace{\tfrac{3}{9}}_{\text{Cool}}\cdot\underbrace{\tfrac{3}{9}}_{\text{High}}\cdot\underbrace{\tfrac{3}{9}}_{\text{Strong}} \approx 0.0082,
\qquad
P(X \mid \text{No}) = \tfrac{3}{5}\cdot\tfrac{1}{5}\cdot\tfrac{4}{5}\cdot\tfrac{3}{5} = 0.0576
$$

- **Posterior calculation:** Multiply each likelihood by the class prior:
  - $P(\text{Yes} \mid X) \propto 0.0082 \times 0.64 \approx 0.0053$
  - $P(\text{No} \mid X) \propto 0.0576 \times 0.36 \approx 0.0206$
  - Normalize edersek: $P(\text{No} \mid X) = 0.0206 / (0.0053 + 0.0206) \approx 0.795$.
- **Decision:** Since $P(\text{No} \mid X)$ is higher, we predict **"No"** for PlayTennis.

### Naive Bayes with Textual Data (Text Classification)

Naive Bayes is commonly applied in text classification, using probabilities to predict the class of a document. For example, we might compute the probability that a document belongs to the "ML" category given the words it contains:

$$
P(C = \text{"ML"} \mid w_1 = \text{"Naive"}, w_2 = \text{"bayes"}, w_3 = \text{"frequently"}, \dots)
$$

- **Bag-of-words model:** Text documents are transformed into bag-of-words representations to create a vector space model (kelime sırası atılır).
- **Feature representation:** Each unique word (feature) can indicate whether it exists in a document (**binary**) or how often it appears (**count**).
- **Binary and count models:**
  - **Binary features (Bernoulli document model):** presence or absence of a word — each term gets 1 if present, 0 if absent.
  - **Count features (Multinomial document model):** captures word frequency within a document — each term's frequency is counted.
  - Both models allow Naive Bayes to handle textual data effectively.
- Örnek dokümanda "THE", "TO", "WINNER" gibi kelimeler sayılır; Naive Bayes ya varlık (Bernoulli) ya da frekans (Multinomial) üzerinden uygulanır.

```python
>>> from sklearn.feature_extraction.text import CountVectorizer
>>> vectorizer = CountVectorizer()
>>> corpus = [
...     'This is the first document.',
...     'This is the second second document.',
...     'And the third one.',
...     'Is this the first document?',
... ]
>>> X = vectorizer.fit_transform(corpus)
>>> vectorizer.get_feature_names_out()
array(['and', 'document', 'first', 'is', 'one', 'second', 'the',
       'third', 'this'], ...)

>>> X.toarray()
array([[0, 1, 1, 1, 0, 0, 1, 0, 1],
       [0, 1, 0, 1, 0, 2, 1, 0, 1],
       [1, 0, 0, 0, 1, 0, 1, 1, 0],
       [0, 1, 1, 1, 0, 0, 1, 0, 1]]...)
```

> Kaynak: [8.2. Feature extraction — The Bag of Words representation](https://scikit-learn.org/stable/modules/feature_extraction.html#common-vectorizer-usage) — scikit-learn 1.10 User Guide (ardışık doctest hücreleri birleştirildi). Bu matris Multinomial model girdisidir; `binary=True` verilirse Bernoulli girdisi olur.

### Classification with Bernoulli Model

![Sport ve Informatics dokümanlarının binary matrisleri; vocabulary](fig/image105.png)

- **Data setup:**
  - Documents are represented in binary format: presence (1) or absence (0) of each vocabulary word.
  - Vocabulary: $w_1$ = goal, $w_2$ = tutor, $w_3$ = variance, $w_4$ = speed, $w_5$ = drink, $w_6$ = defence, $w_7$ = performance, $w_8$ = field.
- **Class priors:**
  - $P(Y = \text{Sport}) = 6/11$
  - $P(Y = \text{Informatics}) = 5/11$
- **Likelihoods:** For each term $w_t$, $P(w_t \mid Y=k) = n_k(w_t)/N_k$ = $w_t$'yi içeren $k$ sınıfı doküman sayısı / $k$ sınıfı doküman sayısı.
  - Sport (sütun toplamları): $w_1{:}\,3/6$, $w_2{:}\,1/6$, $w_3{:}\,2/6$, $w_4{:}\,3/6$, $w_5{:}\,3/6$, $w_6{:}\,4/6$, $w_7{:}\,4/6$, $w_8{:}\,4/6$
  - Informatics: $w_1{:}\,1/5$, $w_2{:}\,3/5$, $w_3{:}\,3/5$, $w_4{:}\,1/5$, $w_5{:}\,1/5$, $w_6{:}\,1/5$, $w_7{:}\,3/5$, $w_8{:}\,1/5$
- **Bernoulli likelihood** — dokümanda **olmayan** kelimeler de $(1 - P)$ ile hesaba girer:

$$
P(X \mid Y=k) = \prod_{t=1}^{|V|}\left[X_t\,P(w_t \mid Y=k) + (1 - X_t)\left(1 - P(w_t \mid Y=k)\right)\right]
$$

- **Test document:** $X_{\text{new}} = [1, 0, 0, 1, 1, 1, 0, 1]$
- **Posterior calculation** (normalize edilmemiş):

$$
P(\text{Sport} \mid X_{\text{new}}) \propto \tfrac{6}{11}\cdot\tfrac{3}{6}\cdot\left(1-\tfrac{1}{6}\right)\cdot\left(1-\tfrac{2}{6}\right)\cdot\tfrac{3}{6}\cdot\tfrac{3}{6}\cdot\tfrac{4}{6}\cdot\left(1-\tfrac{4}{6}\right)\cdot\tfrac{4}{6} \approx 5.6 \times 10^{-3}
$$

$$
P(\text{Informatics} \mid X_{\text{new}}) \propto \tfrac{5}{11}\cdot\tfrac{1}{5}\cdot\tfrac{2}{5}\cdot\tfrac{2}{5}\cdot\tfrac{1}{5}\cdot\tfrac{1}{5}\cdot\tfrac{1}{5}\cdot\tfrac{2}{5}\cdot\tfrac{1}{5} \approx 9.3 \times 10^{-6}
$$

- **Classification decision:** Since $P(\text{Sport} \mid X_{\text{new}}) > P(\text{Informatics} \mid X_{\text{new}})$, classify the document as **Sport**.

### Classification with Multinomial Model

**Training data:** Matrix $X$, document $i$'nin feature vektörü $X_i$.

- $X_{i,t}$: $w_t$ kelimesinin doküman $i$'de geçme sayısı
- $z_{i,k}$: doküman $i$ sınıf $y_k$'ya aitse 1, değilse 0

**Parameter estimation (MLE):**

$$
\text{Priors: } P(Y = y_k) \approx \frac{N_k}{N},
\qquad
\text{Likelihoods: } P(w_t \mid Y = y_k) \approx \frac{\sum_{i=1}^{N} X_{i,t}\,z_{i,k}}{\sum_{t'=1}^{|V|}\sum_{i=1}^{N} X_{i,t'}\,z_{i,k}}
$$

- Yani $P(w_t \mid Y=y_k)$ = $w_t$'nin $y_k$ sınıfı dokümanlarındaki **relative frequency**'si: o sınıftaki $w_t$ sayısı / o sınıftaki toplam kelime sayısı.

**Classify a new document $D$ with feature vector $X$:**

$$
P(Y = y_k \mid X) \propto P(Y = y_k)\,P(X \mid Y = y_k),
\qquad
P(X \mid Y = y_k) = \prod_{t=1}^{|V|} P(w_t \mid Y = y_k)^{X_t}
$$

- (Multinomial katsayısı sınıftan bağımsız olduğu için atılmıştır.)
- **Example** — notice that words **not** appearing in $X^{\text{new}}$ do not affect classification (üs 0 → çarpan 1; Bernoulli'den farkı bu):

$$
X^{\text{new}} = [3, 1, 0, 0]
\;\Rightarrow\;
P([3,1,0,0] \mid S) = P(w_1 \mid S)^3 \times P(w_2 \mid S)^1 \times P(w_3 \mid S)^0 \times P(w_4 \mid S)^0
$$

| | **Bernoulli model** | **Multinomial model** |
|---|---|---|
| Feature | Kelime var / yok (0/1) | Kelime sayısı |
| Olmayan kelimeler | $(1-p)$ ile katkı yapar | Etkisiz (üs 0) |
| Tekrar | Önemsiz | Önemli |
| Uygun olduğu yer | Kısa metin, küçük vocabulary | Uzun dokümanlar |
| scikit-learn | `BernoulliNB` | `MultinomialNB` |

```python
>>> import numpy as np
>>> rng = np.random.RandomState(1)
>>> X = rng.randint(5, size=(6, 100))
>>> y = np.array([1, 2, 3, 4, 5, 6])
>>> from sklearn.naive_bayes import MultinomialNB
>>> clf = MultinomialNB()
>>> clf.fit(X, y)
MultinomialNB()
>>> print(clf.predict(X[2:3]))
[3]
```

> Kaynak: [MultinomialNB](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.MultinomialNB.html) — scikit-learn 1.10 API, Examples

```python
>>> import numpy as np
>>> rng = np.random.RandomState(1)
>>> X = rng.randint(5, size=(6, 100))
>>> Y = np.array([1, 2, 3, 4, 4, 5])
>>> from sklearn.naive_bayes import BernoulliNB
>>> clf = BernoulliNB()
>>> clf.fit(X, Y)
BernoulliNB()
>>> print(clf.predict(X[2:3]))
[3]
```

> Kaynak: [BernoulliNB](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.BernoulliNB.html) — scikit-learn 1.10 API, Examples (`binarize=0.0` varsayılanıyla sayılar 0/1'e çevrilir)

Sürekli feature'lar için (ör. iris ölçümleri) $P(x_i \mid y)$ Gaussian kabul edilir — **Gaussian Naive Bayes**:

$$
P(x_i \mid y) = \frac{1}{\sqrt{2\pi\sigma_y^2}}\exp\left(-\frac{(x_i - \mu_y)^2}{2\sigma_y^2}\right)
$$

```python
>>> from sklearn.datasets import load_iris
>>> from sklearn.model_selection import train_test_split
>>> from sklearn.naive_bayes import GaussianNB
>>> X, y = load_iris(return_X_y=True)
>>> X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.5, random_state=0)
>>> gnb = GaussianNB()
>>> y_pred = gnb.fit(X_train, y_train).predict(X_test)
>>> print("Number of mislabeled points out of a total %d points : %d"
...       % (X_test.shape[0], (y_test != y_pred).sum()))
Number of mislabeled points out of a total 75 points : 4
```

> Kaynak: [1.9. Naive Bayes — Gaussian Naive Bayes](https://scikit-learn.org/stable/modules/naive_bayes.html#gaussian-naive-bayes) — scikit-learn 1.10 User Guide

### Things to Know About Naive Bayes Implementations

1. **Log kullan:** Don't multiply a bunch of probability values; instead, **sum their logs**. Floating point arithmetic may fail otherwise (çok sayıda küçük olasılığın çarpımı **underflow** ile 0'a düşer). Log monoton olduğu için argmax değişmez:

$$
y_{\text{new}} = \arg\max_{y_k} P(Y=y_k)\prod P(X_{\text{new}} \mid Y=y_k)
= \arg\max_{y_k}\left(\log P(Y=y_k) + \sum \log P(X_{\text{new}} \mid Y=y_k)\right)
$$

2. **Laplace smoothing:** Query'de o sınıfın training dokümanlarında hiç geçmemiş (unique) bir kelime olabilir; o zaman $P(x_{\text{unique}} \mid Y) = 0$ olur ve tüm çarpım sıfırlanır. Laplace (add-one) smoothing her sayıma küçük bir değer ekleyerek bunu çözer:

$$
\text{MLE: } P(w \mid C=c) = \frac{V_{cw}}{\sum_{w' \in V} V_{cw'}}
\qquad\longrightarrow\qquad
\text{Laplace: } P(w \mid C=c) = \frac{V_{cw} + 1}{\left(\sum_{w' \in V} V_{cw'}\right) + |V|}
$$

   - $V_{cw}$: $w$ kelimesinin $c$ sınıfında geçme sayısı, $|V|$: vocabulary büyüklüğü. scikit-learn'de bu `alpha` parametresidir (`alpha=1.0` → Laplace, $0 < \alpha < 1$ → Lidstone).
3. **N-gram'lar:** You can incorporate bigrams, trigrams as well (ör. `CountVectorizer(ngram_range=(1, 2))`) — kelime sırasından bir miktar bilgi geri kazanılır.

```python
>>> bigram_vectorizer = CountVectorizer(ngram_range=(1, 2),
...                                     token_pattern=r'\b\w+\b', min_df=1)
>>> analyze = bigram_vectorizer.build_analyzer()
>>> analyze('Bi-grams are cool!') == (
...     ['bi', 'grams', 'are', 'cool', 'bi grams', 'grams are', 'are cool'])
True
```

> Kaynak: [8.2. Feature extraction — Limitations of the Bag of Words representation](https://scikit-learn.org/stable/modules/feature_extraction.html#limitations-of-the-bag-of-words-representation) — scikit-learn 1.10 User Guide

### Sık yapılan hatalar / sınav tuzakları

- Bayes formülünde paydayı (evidence) unutmak: $P(C \mid X) = P(X \mid C)P(C)$ **değil**, $\propto$. Karşılaştırmada atılabilir, ama gerçek olasılık istenirse normalize edilmeli.
- Prior'ı ihmal etmek (kanser testi örneği: iyi test + nadir hastalık → düşük posterior).
- Bernoulli modelde dokümanda olmayan kelimelerin $(1-p)$ katkısını atlamak; Multinomial'de ise eklemek.
- Smoothing yapmadan sıfır olasılık; log almadan underflow.
- Naive Bayes'in olasılık **çıktıları** (independence varsayımı yüzünden) genelde kötü kalibre olur; ama **sınıflandırma** kararı çoğu zaman yine iyidir.
- Bayes error'u "eğitim hatası" sanmak: o, gerçek dağılımlar bilinse bile kaçınılamayan minimum hatadır.

### Endüstride

- `sklearn.naive_bayes`: `MultinomialNB` / `ComplementNB` (metin), `BernoulliNB` (binary), `GaussianNB` (sürekli), `CategoricalNB`; `partial_fit` ile out-of-core eğitim.
- Spam filtreleme, duygu analizi ve doküman sınıflandırmada hızlı ve güçlü baseline (TF-IDF + NB).
- Olasılık kalibrasyonu gerekiyorsa `CalibratedClassifierCV`; reject option / maliyet matrisi kararları posterior üzerinden iş kuralı olarak uygulanır.

### Kaynaklar

- Bishop, C. M. (2006). *Pattern Recognition and Machine Learning* — §1.5 (decision theory: minimizing misclassification, loss matrix, reject option, inference vs decision), §4.2 (probabilistic generative models). [Açık erişim PDF sayfası](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)
- Mitchell, T. M. (1997). *Machine Learning* — Bölüm 6 (Bayesian Learning; §6.9 Naive Bayes classifier, §6.10 text classification), Table 3.2 (PlayTennis). [Kitap sayfası](https://www.cs.cmu.edu/~tom/mlbook.html)
- Hastie, Tibshirani, Friedman — *ESL*, §2.4 (Bayes classifier, Bayes rate), §6.6.3 (Naive Bayes). [Açık erişim](https://hastie.su.domains/ElemStatLearn/)
- McCallum, A., Nigam, K. (1998). A Comparison of Event Models for Naive Bayes Text Classification. *AAAI-98 Workshop on Learning for Text Categorization*. [PDF](http://www.kamalnigam.com/papers/multinomial-aaaiws98.pdf)
- Manning, Raghavan, Schütze (2008). *Introduction to Information Retrieval*, Bölüm 13 (Text classification and Naive Bayes). [Açık erişim](https://nlp.stanford.edu/IR-book/)
- scikit-learn User Guide: [Naive Bayes](https://scikit-learn.org/stable/modules/naive_bayes.html), [Feature extraction](https://scikit-learn.org/stable/modules/feature_extraction.html)

## Week 7 — Support Vector Machine (SVM)

**Bu bölümde:**

- Binary classification ve linear classifier $f(\mathbf{x}) = \mathbf{w}^T\mathbf{x} + b$
- Maximum margin, support vectors, margin genişliği $2/\lVert\mathbf{w}\rVert$ ve hard-margin optimizasyonu
- Noisy data: slack variables, soft margin, $C$ parametresi ve hinge loss
- Non-linear SVM: feature map $\Phi$, primal vs dual, kernel trick (linear, polynomial, RBF)
- RBF SVM'de $C$ ve $\sigma$'nın etkisi; multi-class SVM (one-vs-rest)

### Overview of Binary Classification

Given training data $(\mathbf{x}_i, y_i)$ for $i = 1 \dots N$:

- $\mathbf{x}_i \in \mathbb{R}^d$: $\mathbf{x}_i$ is a point in $d$-dimensional space ($d$-boyutlu uzayda bir nokta).
- $y_i \in \{-1, +1\}$: label is either $+1$ or $-1$.

Learn a classifier function $f(\mathbf{x})$ that separates the data points based on their labels, such that:

$$
f(\mathbf{x}_i) \begin{cases} \geq 0 & \text{if } y_i = +1 \\ < 0 & \text{if } y_i = -1 \end{cases}
$$

- A classification is **correct** if $y_i f(\mathbf{x}_i) > 0$ (iki koşulu tek ifadede birleştirir).

![Sol: linearly separable, sağ: non-linearly separable veri](fig/image110.png)

- **Left:** Linearly separable data (doğrusal olarak ayrılabilir).
- **Right:** Non-linearly separable data (tek bir doğruyla ayrılamaz).

### Linear Classifiers

A linear classifier has the form:

$$
f(\mathbf{x}) = \mathbf{w}^T\mathbf{x} + b
$$

- In 2D the discriminant is a **line**; in general it is a **hyperplane**.
- $\mathbf{w}$ is the **normal** to the line (doğruya dik), also called the **weight vector**.
- $b$ is the **bias**.
- Left side: points with $f(\mathbf{x}) < 0$; right side: points with $f(\mathbf{x}) > 0$; the line $f(\mathbf{x}) = 0$ separates the classes.

![Linear classifier: f(x) = 0 sınırı](fig/image111.png)

### Finding the Best Weight Vector $\mathbf{w}$

- In linear classification, selecting the optimal weight vector $\mathbf{w}$ is essential for effective separation of the classes.
- Many separating lines are possible for a binary problem, but not all of them provide optimal separation (soldaki doğru noktalara çok yakın geçiyor).

![İki farklı ayırıcı doğru](fig/image112.png)

### Maximum Margin Solution

- The best choice of $\mathbf{w}$ is the one that gives the **maximum margin** solution.
- This solution is the **most stable under perturbations** of the inputs: it maximizes the distance between the closest points of each class and the separating line (girdiler biraz oynasa bile sınıf değişmez).
- Each candidate line is a different possible boundary; the line with the maximum margin is the most effective and stable boundary.

### Classifier Margin

- The **margin** of a linear classifier is the width by which the decision boundary can be increased before it hits a data point.
- The classifier function:

$$
f(\mathbf{x}, \mathbf{w}, b) = \operatorname{sign}(\mathbf{w}^T\mathbf{x} + b)
$$

- Points labeled $+1$ and $-1$ belong to different classes; the blue band in the figure is the margin — the empty space between the data points and the decision boundary.

![Classifier margin (mavi bant)](fig/image113.png)

### Support Vector Machine (SVM)

- (Hard-margin) SVM is used for **linearly separable** data.
- SVM finds the hyperplane that **maximizes the margin** between the two classes.
- In the figure the black line is the optimal hyperplane, the dotted lines mark the margin boundaries, and the circled points are the support vectors that define the margin.

**Support vectors:**

- The data points **closest to the decision boundary**, lying on the margin boundaries (soft margin'de margin'i ihlal eden noktalar da support vector'dür — yani $\alpha_i > 0$ olan tüm noktalar).
- They are critical in defining the optimal hyperplane, as they "support" the margin boundaries. Diğer noktaları silsen çözüm değişmez.

$$
f(\mathbf{x}) = \sum_{i} \alpha_i y_i\,(\mathbf{x}_i^T\mathbf{x}) + b
$$

- $\alpha_i$: weight of each training point; $\alpha_i \neq 0$ only for support vectors.
- $\mathbf{w} = \sum_i \alpha_i y_i \mathbf{x}_i$: the weight vector is a linear combination of the support vectors.
- $\lvert b\rvert / \lVert\mathbf{w}\rVert$: distance from the origin to the decision boundary.

![Support vectors, w ve b/||w||](fig/image114.png)

![SVM'in orijinal paper'ındaki ayrılabilir örnek: optimal hyperplane (kesikli), optimal margin ve gri karelerle işaretli support vector'ler.](fig/paper_cortes1995_fig2.png)

> Figür: Cortes & Vapnik (1995), *Support-Vector Networks*, Machine Learning 20, Figure 2 — [Springer açık PDF](https://link.springer.com/content/pdf/10.1007/BF00994018.pdf)

Figürde margin'i belirleyen sadece 3 nokta var (gri kareler): ikisi × sınıfından, biri ○ sınıfından. Diğer tüm noktalar silinse ya da margin dışında yer değiştirse optimal hyperplane aynı kalır. "$\alpha_i \neq 0$ sadece support vector'ler için" ifadesinin görsel karşılığı bu.

### SVM Sketch Derivation

**Normalization choice:** Since $\mathbf{w}^T\mathbf{x} + b = 0$ and $c(\mathbf{w}^T\mathbf{x} + b) = 0$ define the **same plane**, we are free to choose the normalization (scale) of $\mathbf{w}$. Choose it such that:

- $\mathbf{w}^T\mathbf{x}_+ + b = +1$ for positive support vectors,
- $\mathbf{w}^T\mathbf{x}_- + b = -1$ for negative support vectors.

Subtracting gives $\mathbf{w}^T(\mathbf{x}_+ - \mathbf{x}_-) = 2$. The margin is the projection of $(\mathbf{x}_+ - \mathbf{x}_-)$ onto the unit normal $\mathbf{w}/\lVert\mathbf{w}\rVert$:

$$
M = \frac{\mathbf{w}}{\lVert\mathbf{w}\rVert}\cdot(\mathbf{x}_+ - \mathbf{x}_-) = \frac{\mathbf{w}^T(\mathbf{x}_+ - \mathbf{x}_-)}{\lVert\mathbf{w}\rVert} = \frac{2}{\lVert\mathbf{w}\rVert}
$$

- $\lVert\mathbf{w}\rVert$: magnitude (norm) of the weight vector; $\mathbf{x}_+$, $\mathbf{x}_-$: positive and negative support vectors.

![Margin width M = 2/|w|](fig/image116.png)

### SVM Optimization

Learning the SVM can be framed as an optimization problem. **Objective:** maximize the margin between the two classes.

1. **Maximize-margin formulation:**

$$
\max_{\mathbf{w}} \frac{2}{\lVert\mathbf{w}\rVert}
\quad\text{subject to}\quad
\mathbf{w}^T\mathbf{x}_i + b \begin{cases} \geq 1 & \text{if } y_i = +1 \\ \leq -1 & \text{if } y_i = -1 \end{cases}
\quad\text{for } i = 1 \dots N
$$

2. **Equivalent minimization problem:**

$$
\min_{\mathbf{w}} \lVert\mathbf{w}\rVert^2
\quad\text{subject to}\quad
y_i(\mathbf{w}^T\mathbf{x}_i + b) \geq 1 \quad\text{for } i = 1 \dots N
$$

- This is a **quadratic optimization problem** (convex QP) with **linear constraints**.
- Convex olduğu için **unique (global) minimum** garanti edilir — local minimum derdi yok (neural network'lerin aksine).
- (Ders kitaplarında genellikle $\frac{1}{2}\lVert\mathbf{w}\rVert^2$ yazılır; sabit çarpan çözümü değiştirmez.)

### Dataset with Noise

- **Hard margin:** requires all data points to be classified correctly → **no training error**.
- **Challenges with noisy data:**
  - Real-world datasets often contain noise.
  - With a hard margin, a single noisy point can make the problem infeasible or force a very narrow, unstable margin (misclassification on new data).

![Bir mavi nokta kırmızıların arasında: noisy veri](fig/image119.png)

**Solutions to handle noisy data:**

- **Solution 1: Use very powerful kernels** — the boundary bends around every point. However, this may lead to **overfitting**: the model learns the noise instead of the actual pattern.
- **Solution 2: Allow violations (soft margin)** — a solution with a **larger margin** is often preferable, even if a constraint is violated. This helps to generalize better on new data.
  - There is a **trade-off** between maximizing the margin and minimizing the number of mistakes on the training data.
  - A larger margin may involve some training errors but provides better generalization.

### Slack Variables

- **Slack variables** $\xi_i \geq 0$ are introduced to handle points that fall on the wrong side of the margin:
  - $\xi_i = 0$: point is on the correct side of (or on) the margin.
  - $0 < \xi_i \leq 1$: **margin violation**, but correctly classified (point is between the margin and the correct side of the hyperplane).
  - $\xi_i > 1$: **misclassification** — the point lies on the wrong side of the hyperplane.
- Circled points are support vectors; slack variables indicate margin violations and misclassifications. Margin width is still $2/\lVert\mathbf{w}\rVert$. (Noktanın kendi margin çizgisine uzaklığı $\xi_i/\lVert\mathbf{w}\rVert$'dir.)

![Slack variables: margin violation ve misclassified point](fig/image120.png)

### Soft Margin Solution

The optimization problem for the soft margin becomes:

$$
\min_{\mathbf{w}\in\mathbb{R}^d,\;\xi_i\in\mathbb{R}^+} \lVert\mathbf{w}\rVert^2 + C\sum_{i}^{N}\xi_i
\quad\text{subject to}\quad
y_i(\mathbf{w}^T\mathbf{x}_i + b) \geq 1 - \xi_i \quad\text{for } i = 1 \dots N
$$

- $C$ is a **regularization parameter** that balances margin maximization and error minimization:
  - **Small $C$:** constraints can be easily ignored → **larger margin** (more violations allowed, daha çok regularization).
  - **Large $C$:** constraints are hard to ignore → **narrower margin**.
  - **$C = \infty$:** enforces the **hard margin** solution.
- Every constraint can be satisfied if $\xi_i$ is sufficiently large (problem hep feasible).
- Still a quadratic problem with linear constraints → **unique minimum**.
- Only **one parameter**, $C$, needs to be chosen (genelde cross-validation ile).

![C = ∞ (hard margin) vs C = 10 (soft margin)](fig/image122.png)

### Optimization and the Hinge Loss

Learning an SVM has been formulated as a constrained optimization problem over $\mathbf{w}$ and $\xi$. The constraint $y_i(\mathbf{w}^T\mathbf{x}_i + b) \geq 1 - \xi_i$ can be written concisely as

$$
y_i f(\mathbf{x}_i) \geq 1 - \xi_i
$$

which, together with $\xi_i \geq 0$, is equivalent to

$$
\xi_i = \max\left(0,\, 1 - y_i f(\mathbf{x}_i)\right)
$$

Hence the learning problem is equivalent to the **unconstrained** optimization problem over $\mathbf{w}$:

$$
\min_{\mathbf{w}\in\mathbb{R}^d} \underbrace{\lVert\mathbf{w}\rVert^2}_{\text{regularization}} + C\sum_{i}^{N}\underbrace{\max\left(0,\, 1 - y_i f(\mathbf{x}_i)\right)}_{\text{loss function (hinge loss)}}
$$

Hinge loss'un üç durumu:

1. $y_i f(\mathbf{x}_i) > 1$: point is **outside the margin** (doğru tarafta) → no contribution to the loss.
2. $y_i f(\mathbf{x}_i) = 1$: point is **on the margin** → no contribution to the loss, as in the hard-margin case.
3. $y_i f(\mathbf{x}_i) < 1$: point **violates the margin** constraint → contributes $1 - y_i f(\mathbf{x}_i)$ to the loss (linear ceza).

- Bunu şöyle düşün: Week 5'teki Ridge ile aynı kalıp — "loss + $\lambda\lVert\mathbf{w}\rVert^2$"; sadece loss squared error yerine hinge loss, ve $C \sim 1/\lambda$.

### Non-Linear SVMs

- The idea is to transform the original input space into a **higher-dimensional feature space**.
- In this new space, the training set may become linearly separable.
- The transformation is $\Phi: \mathbf{x} \mapsto \Phi(\mathbf{x})$, $\mathbb{R}^d \to \mathbb{R}^D$.

**Handling data that is not linearly separable:**

- Introduce slack variables to allow some margin violations: $\min \lVert\mathbf{w}\rVert^2 + C\sum_i \xi_i$ subject to $y_i(\mathbf{w}^T\mathbf{x}_i + b) \geq 1 - \xi_i$, $i = 1 \dots N$.
- If a linear classifier is not suitable at all (ör. halka şeklindeki veri), other approaches are needed:

**Solution 1: Use polar coordinates**

- Transform the data into polar coordinates: $\Phi(x_1, x_2) \to (r, \theta)$.
- In polar coordinates the data becomes linearly separable ($r$ ekseninde bir eşik yeterli), even though it is non-linear in the original space.

![Kartezyen → polar dönüşüm](fig/image126.png)

**Solution 2: Map data to higher dimensions**

- Map the data to a higher-dimensional space where it may become linearly separable:

$$
\Phi: \begin{pmatrix} x_1 \\ x_2 \end{pmatrix} \mapsto \begin{pmatrix} x_1^2 \\ x_2^2 \\ \sqrt{2}\,x_1x_2 \end{pmatrix}, \qquad \mathbb{R}^2 \to \mathbb{R}^3
$$

- In 3D, the data becomes linearly separable (bir düzlemle).
- The classifier in the transformed space is $f(\mathbf{x}) = \mathbf{w}^T\Phi(\mathbf{x}) + b$, where $\Phi(\mathbf{x})$ is called a **feature map**.

![R² → R³ dönüşüm ve ayırıcı düzlem](fig/image127.png)

![Φ: R^d → R^D, feature space'te f(x) = 0](fig/image128.png)

### Primal Classifier in Feature Space

The optimization problem in the transformed feature space (**primal problem**):

$$
\min_{\mathbf{w}\in\mathbb{R}^D} \lVert\mathbf{w}\rVert^2 + C\sum_{i}^{N}\max\left(0,\, 1 - y_i f(\mathbf{x}_i)\right),
\qquad f(\mathbf{x}) = \mathbf{w}^T\Phi(\mathbf{x}) + b
$$

- $C$: regularization parameter balancing margin and loss.

**Dual problem** (Lagrange multipliers $\alpha_i$ ile):

$$
\max_{\alpha_i \geq 0}\; \sum_{i}\alpha_i - \frac{1}{2}\sum_{j,k}\alpha_j\alpha_k y_j y_k\,(\mathbf{x}_j^T\mathbf{x}_k)
\quad\text{subject to}\quad 0 \leq \alpha_i \leq C\;\;\forall i, \quad \sum_i \alpha_i y_i = 0
$$

- Mapping $\mathbf{x}$ to $\Phi(\mathbf{x})$ allows separation in the transformed space where the data is separable.
- But solving for $\mathbf{w}$ in the high-dimensional space $\mathbb{R}^D$ can be computationally challenging: if $D \gg d$, there are many more parameters to learn for $\mathbf{w}$. Can this be avoided?
- Learning the **primal** requires solving for $\mathbf{w} \in \mathbb{R}^D$, while the **dual** requires solving for $\boldsymbol\alpha \in \mathbb{R}^N$.
- If $N \ll D$, solving the dual is more efficient.
- The dual only involves **dot products** of data points — this is what makes kernel methods possible.

### Dual Classifier in Transformed Feature Space

$$
\begin{aligned}
\text{Classifier:}\quad f(\mathbf{x}) &= \sum_{i}^{N}\alpha_i y_i\,\mathbf{x}_i^T\mathbf{x} + b
\;\;\rightarrow\;\; f(\mathbf{x}) = \sum_{i}^{N}\alpha_i y_i\,\Phi(\mathbf{x}_i)^T\Phi(\mathbf{x}) + b \\
\text{Learning:}\quad &\max_{\alpha_i \geq 0}\sum_i\alpha_i - \frac{1}{2}\sum_{j,k}\alpha_j\alpha_k y_j y_k\,\Phi(\mathbf{x}_j)^T\Phi(\mathbf{x}_k)
\end{aligned}
$$

subject to $0 \leq \alpha_i \leq C$ for all $i$, and $\sum_i \alpha_i y_i = 0$.

**$\Phi$ fonksiyonu ve çiftlerin kullanımı:**

- $\Phi(\mathbf{x})$ veriyi yüksek boyutlu bir uzaya yansıtır; böylece doğrusal olarak ayrılamayan veri, yüksek boyutta doğrusal olarak ayrılabilir hâle gelir.
- Ancak $\Phi$ formüllerde **sadece çiftler hâlinde**, $\Phi(\mathbf{x}_n)^T\Phi(\mathbf{x}_m)$ şeklinde geçer. Buna **kernel trick** denir: veriyi yüksek boyutlu uzaya çıkarmadan, yalnızca noktalar arasındaki iç çarpımı (dot product) hesaplayarak işlemi kolaylaştırırız.

**Sadece $\boldsymbol\alpha$ vektörünü öğrenmek yeterli:**

- Dot product'lar hesaplandıktan sonra sadece $\boldsymbol\alpha$ vektörünü öğrenmek yeterlidir; bu vektör her veri noktasının karar sınırına katkısını ifade eder.
- $D$ boyutlu uzaya açıkça geçmeye gerek kalmaz, bu da hesaplama maliyetini azaltır.

**Kernel fonksiyonu:**

$$
k(\mathbf{x}_j, \mathbf{x}_i) = \Phi(\mathbf{x}_j)^T\Phi(\mathbf{x}_i)
$$

- Kernel fonksiyonu iki veri noktası arasındaki **benzerliği** (feature space'teki iç çarpım) ifade eder.
- Verileri doğrudan yüksek boyutlu uzaya geçirmeden aralarındaki ilişkileri modellememizi sağlar.

**Sınıflandırıcı (classifier):**

$$
f(\mathbf{x}) = \sum_{i}^{N}\alpha_i y_i\,k(\mathbf{x}_i, \mathbf{x}) + b
$$

- $\alpha_i$: support vector'lerin katkı katsayısı; $y_i$: etiketler; $k(\mathbf{x}_i, \mathbf{x})$: kernel (benzerlik); $b$: bias.
- Bu fonksiyon yeni bir $\mathbf{x}$ verisinin sınıfını belirler ($\operatorname{sign}(f(\mathbf{x}))$).

**Öğrenme problemi (learning):** SVM'nin optimizasyonu, $\alpha$ değerlerini bulmayı içerir:

$$
\max_{\alpha_i \geq 0}\sum_i\alpha_i - \frac{1}{2}\sum_{j,k}\alpha_j\alpha_k y_j y_k\,k(\mathbf{x}_j, \mathbf{x}_k)
$$

- Koşullar:
  - $0 \leq \alpha_i \leq C$: değerler 0 ile $C$ arasında sınırlıdır; $C$ modelin esnekliğini kontrol eder. ($\alpha_i = 0$: support vector değil; $0 < \alpha_i < C$: tam margin üzerinde; $\alpha_i = C$: margin'i ihlal eden nokta.)
  - $\sum_i \alpha_i y_i = 0$: denge koşulu ($b$'ye göre türevden gelir).

### Kernel Trick

Örnek — yukarıdaki $\Phi$ için iç çarpım:

$$
\begin{aligned}
\Phi(\mathbf{x})^T\Phi(\mathbf{z}) &= \left(x_1^2,\, x_2^2,\, \sqrt{2}x_1x_2\right)\begin{pmatrix} z_1^2 \\ z_2^2 \\ \sqrt{2}z_1z_2 \end{pmatrix} \\
&= x_1^2z_1^2 + x_2^2z_2^2 + 2x_1x_2z_1z_2 \\
&= (x_1z_1 + x_2z_2)^2 \\
&= (\mathbf{x}^T\mathbf{z})^2
\end{aligned}
$$

- Using the kernel trick, we can learn and apply classifiers **without explicitly computing $\Phi(\mathbf{x})$**.
- For this transformation we only need the kernel $k(\mathbf{x}, \mathbf{z}) = (\mathbf{x}^T\mathbf{z})^2$ — 3 boyutlu vektör hiç kurulmadı.
- The complexity of learning depends on $N$ (worst case about $O(N^3)$ for a generic QP solver; libsvm pratikte $O(d \cdot N^2)$ ile $O(d \cdot N^3)$ arası) and **not** on the feature-space dimensionality $D$.

**a. Linear kernel**

$$
k(\mathbf{x}, \mathbf{x}') = \mathbf{x}^T\mathbf{x}'
$$

- Used when the data is (nearly) linearly separable in its original form. It computes the dot product between $\mathbf{x}$ and $\mathbf{x}'$, which measures their similarity.

**b. Polynomial kernel**

$$
k(\mathbf{x}, \mathbf{x}') = \left(1 + \mathbf{x}^T\mathbf{x}'\right)^d \quad\text{for any degree } d > 0
$$

- Handles more complex patterns via polynomial relationships (tüm $\le d$ dereceli feature çarpımları). Useful when the data has some curvature but doesn't need a very complex transformation.

![Cortes & Vapnik'in d = 2 polynomial kernel ile düzlemde kurduğu iki karar sınırı; çift halkalı noktalar support pattern'ler, çarpılar hatalar.](fig/paper_cortes1995_fig5.png)

> Figür: Cortes & Vapnik (1995), *Support-Vector Networks*, Machine Learning 20, Figure 5 — [Springer açık PDF](https://link.springer.com/content/pdf/10.1007/BF00994018.pdf)

Figürde iki sınıf siyah ve beyaz noktalar; kernel $K(\mathbf{u}, \mathbf{v}) = (\mathbf{u} \cdot \mathbf{v} + 1)^2$, yani yukarıdaki polynomial kernel'in $d = 2$ hâli. Input space'te sınır elips (sol) ya da hiperbol benzeri eğriler (sağ) oluyor — feature space'te ise bu sınır düz bir hyperplane. Bazı noktalar soft margin yüzünden yanlış tarafta kalıyor (çarpılar).

**c. Gaussian kernel (Radial Basis Function, RBF)**

$$
k(\mathbf{x}, \mathbf{x}') = \exp\left(-\frac{\lVert\mathbf{x} - \mathbf{x}'\rVert^2}{2\sigma^2}\right) \quad\text{where } \sigma > 0
$$

- Very powerful; can handle highly non-linear data. It maps the data to an **infinite-dimensional** feature space, so it can capture complex patterns.
- $\sigma$ controls the spread of the Gaussian: smaller $\sigma$ → narrower region of influence for each data point.
- scikit-learn'de RBF $\exp(-\gamma\lVert\mathbf{x}-\mathbf{x}'\rVert^2)$ olarak yazılır, yani $\gamma = \dfrac{1}{2\sigma^2}$ (küçük $\sigma$ = büyük `gamma`).

| Kernel | Formül | scikit-learn |
|---|---|---|
| Linear | $\mathbf{x}^T\mathbf{x}'$ | `kernel='linear'` |
| Polynomial | $(\gamma\,\mathbf{x}^T\mathbf{x}' + r)^d$ | `kernel='poly'`, `degree`, `coef0` |
| RBF | $\exp(-\gamma\lVert\mathbf{x}-\mathbf{x}'\rVert^2)$ | `kernel='rbf'`, `gamma` |
| Sigmoid | $\tanh(\gamma\,\mathbf{x}^T\mathbf{x}' + r)$ | `kernel='sigmoid'` |

```python
>>> linear_svc = svm.SVC(kernel='linear')
>>> linear_svc.kernel
'linear'
>>> rbf_svc = svm.SVC(kernel='rbf')
>>> rbf_svc.kernel
'rbf'
```

> Kaynak: [1.4.6. Kernel functions](https://scikit-learn.org/stable/modules/svm.html#kernel-functions) — scikit-learn 1.10 User Guide

Kernel trick'i elle görmek için Gram matrix'i (tüm $k(\mathbf{x}_i, \mathbf{x}_j)$ değerleri) kendimiz hesaplayıp verebiliriz:

```python
>>> import numpy as np
>>> from sklearn.datasets import make_classification
>>> from sklearn.model_selection import train_test_split
>>> from sklearn import svm
>>> X, y = make_classification(n_samples=10, random_state=0)
>>> X_train , X_test , y_train, y_test = train_test_split(X, y, random_state=0)
>>> clf = svm.SVC(kernel='precomputed')
>>> # linear kernel computation
>>> gram_train = np.dot(X_train, X_train.T)
>>> clf.fit(gram_train, y_train)
SVC(kernel='precomputed')
>>> # predict on training examples
>>> gram_test = np.dot(X_test, X_train.T)
>>> clf.predict(gram_test)
array([0, 1, 0])
```

> Kaynak: [1.4.6.2. Custom Kernels — Using the Gram matrix](https://scikit-learn.org/stable/modules/svm.html#using-the-gram-matrix) — scikit-learn 1.10 User Guide

### SVM Classifier with Gaussian Kernel (RBF SVM)

The Gaussian (RBF) kernel:

$$
k(\mathbf{x}, \mathbf{x}') = \exp\left(-\frac{\lVert\mathbf{x} - \mathbf{x}'\rVert^2}{2\sigma^2}\right)
$$

- $\mathbf{x}$ and $\mathbf{x}'$ are two data points; $\lVert\mathbf{x} - \mathbf{x}'\rVert$ is their Euclidean distance; $\sigma$ controls the spread (width) of the Gaussian.
- It measures **similarity**: close points get a score near 1, far-apart points a score near 0. The result is a smooth, non-linear decision boundary.

![Gaussian kernel'li SVM: kalın çizgi decision boundary, ince çizgiler margin sınırları ve sabit y(x) contour'ları; yeşil halkalı noktalar support vector'ler.](fig/book_prml_fig7_2.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 7.2 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figürdeki veri input space'te lineer ayrılamıyor, ama Gaussian kernel'in feature space'inde ayrılabiliyor; bu yüzden SVM eğri bir sınır çiziyor. Margin'i sadece yeşil halkalı birkaç nokta belirliyor: diğer noktalar margin dışında kaldıkça istenildiği gibi oynatılabilir ve çözüm değişmez (SVM'in sparsity'si).

**Infinite-dimensional feature space:** The Gaussian kernel implicitly maps data to an infinite-dimensional feature space, through an expansion similar to the series for $e^x$:

$$
e^x = 1 + x + \frac{x^2}{2!} + \frac{x^3}{3!} + \frac{x^4}{4!} + \frac{x^5}{5!} + \dots
$$

- $\exp(-\lVert\mathbf{x}-\mathbf{x}'\rVert^2/2\sigma^2) = \exp(-\lVert\mathbf{x}\rVert^2/2\sigma^2)\exp(-\lVert\mathbf{x}'\rVert^2/2\sigma^2)\exp(\mathbf{x}^T\mathbf{x}'/\sigma^2)$ ve son çarpan $\sum_n (\mathbf{x}^T\mathbf{x}')^n/(\sigma^{2n} n!)$ şeklinde açılır — yani **her dereceden** polynomial kernel'in ağırlıklı toplamı.
- So the Gaussian kernel considers all possible polynomial terms, regardless of degree; it behaves as if the data lived in an infinitely complex feature space, enabling the SVM to separate classes that are not linearly separable in the input space.

**The classifier becomes:**

$$
f(\mathbf{x}) = \sum_{i=1}^{N}\alpha_i y_i\,k(\mathbf{x}_i, \mathbf{x}) + b = \sum_{i=1}^{N}\alpha_i y_i\exp\left(-\frac{\lVert\mathbf{x} - \mathbf{x}_i\rVert^2}{2\sigma^2}\right) + b
$$

- $\alpha_i$: weight of each support vector. Some weights are zero — not all data points contribute to the boundary.
- $y_i$: class label of each support vector ($+1$ or $-1$).
- $k(\mathbf{x}_i, \mathbf{x})$: Gaussian kernel, the similarity between support vector $\mathbf{x}_i$ and the new point $\mathbf{x}$.
- $b$: bias term, which helps position the decision boundary.
- The Gaussian kernel lets the SVM create a flexible boundary that handles complex shapes by computing similarities in a high-dimensional space.

**Key points:**

- **Kernel trick:** With kernels like the Gaussian kernel, SVM works in a high-dimensional space without actually transforming the data points; it only computes the similarity between points.
- **Regularization with $C$ and $\sigma$:** $C$ (not in the kernel formula, but part of the SVM objective) controls the trade-off between a larger margin and fewer classification errors; $\sigma$ adjusts the kernel's sensitivity to individual data points.

**Parameter $C$:**

- $C$ controls the trade-off between achieving a larger margin and minimizing classification errors.
- With $C = \infty$, the SVM penalizes misclassification infinitely → **hard margin** (training error %0, 5 support vectors).
- If $C$ is reduced (ör. $C = 100$), the SVM allows some violations to widen the margin → **softer margin** (margin 0.0440 → 0.0519, support vector sayısı 5 → 8). The model becomes more tolerant to noise and less likely to overfit.

![σ = 1.0, C = ∞](fig/image141.png)

![σ = 1.0, C = 100](fig/image142.png)

**Parameter $\sigma$ (width of the Gaussian kernel):**

- $\sigma$ controls the spread of the kernel, i.e., the influence range of each support vector.
- **Smaller $\sigma$** → narrower Gaussian → the classifier behaves more like a **nearest-neighbor** classifier, considering only very close points (boundary daha kıvrımlı; $\sigma = 0.25$'te support vector sayısı 18'e çıkıyor → overfitting riski).
- $\sigma = 1$ gives a balance between local and global influence in these figures.

![σ = 0.25, C = ∞](fig/image143.png)

```python
from sklearn.model_selection import GridSearchCV, StratifiedShuffleSplit
from sklearn.svm import SVC

C_range = np.logspace(-2, 10, 13)
gamma_range = np.logspace(-9, 3, 13)
param_grid = dict(gamma=gamma_range, C=C_range)
cv = StratifiedShuffleSplit(n_splits=5, test_size=0.2, random_state=42)
grid = GridSearchCV(SVC(), param_grid=param_grid, cv=cv)
grid.fit(X, y)

print(
    f"The best parameters are {grid.best_params_} "
    f"with a score of {grid.best_score_:0.2f}"
)
```

> Kaynak: [RBF SVM parameters](https://scikit-learn.org/stable/auto_examples/svm/plot_rbf_parameters.html) — scikit-learn 1.10 example gallery. User Guide: "A low C makes the decision surface smooth, while a high C aims at classifying all training examples correctly"; `gamma` ne kadar büyükse tek bir örneğin etki alanı o kadar küçük.

SVM scale'e duyarlıdır (RBF Euclidean distance kullanır), bu yüzden pipeline içinde standardize et:

```python
>>> import numpy as np
>>> from sklearn.pipeline import make_pipeline
>>> from sklearn.preprocessing import StandardScaler
>>> X = np.array([[-1, -1], [-2, -1], [1, 1], [2, 1]])
>>> y = np.array([1, 1, 2, 2])
>>> from sklearn.svm import SVC
>>> clf = make_pipeline(StandardScaler(), SVC(gamma='auto'))
>>> clf.fit(X, y)
Pipeline(steps=[('standardscaler', StandardScaler()),
                ('svc', SVC(gamma='auto'))])
>>> print(clf.predict([[-0.8, -1]]))
[1]
```

> Kaynak: [SVC](https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVC.html) — scikit-learn 1.10 API, Examples

Support vector'lere eğitimden sonra erişilebilir:

```python
>>> from sklearn import svm
>>> X = [[0, 0], [1, 1]]
>>> y = [0, 1]
>>> clf = svm.SVC()
>>> clf.fit(X, y)
SVC()
>>> clf.predict([[2., 2.]])
array([1])
>>> # get support vectors
>>> clf.support_vectors_
array([[0., 0.],
       [1., 1.]])
>>> # get indices of support vectors
>>> clf.support_
array([0, 1]...)
>>> # get number of support vectors for each class
>>> clf.n_support_
array([1, 1]...)
```

> Kaynak: [1.4.1. Classification](https://scikit-learn.org/stable/modules/svm.html#classification) — scikit-learn 1.10 User Guide (ardışık doctest hücreleri birleştirildi)

### Çok Sınıflı Sınıflandırma (Multi-class): İstediğimiz Şey Nedir?

- Amaç, girdi vektörü $\mathbf{x}$'i $K$ sınıftan birine, yani bir $C_k$ sınıfına atamaktır.
- **Hedef:** Giriş uzayını, karar sınırlarıyla ayrılmış $K$ **karar bölgesine** (decision region) bölen bir karar kuralı geliştirmek.
- Örneğin grafikte $\mathcal{R}_1$, $\mathcal{R}_2$, $\mathcal{R}_3$ bölgeleri her sınıf için ayrılmıştır; bu bölgeleri ayıran çizgiler karar sınırlarıdır ve modelin yeni bir veriyi hangi sınıfa atayacağını belirler.

### İkili Sınıflandırıcılarla Çok Sınıflı Sınıflandırma

Yaygın yaklaşım, problemi ikili (binary) sınıflandırıcılarla basitleştirmektir: her sınıf diğer tüm sınıflara karşı ayrıştırılır (**one-vs-rest**).

- **Öğrenme aşaması:** $K$ adet iki sınıflı (1'e karşı diğerleri) sınıflandırıcı $f_k(\mathbf{x})$ eğitilir; her biri $K$ sınıftan birini diğer tümünden ayırır. Örneğin bir sınıflandırıcı $C_1$'i diğerlerinden, bir başkası $C_2$'yi diğerlerinden ayırır.
- **Sınıflandırma aşaması:** Yeni bir veri için her $f_k(\mathbf{x})$ ile bir skor hesaplanır ve en yüksek skoru veren sınıf seçilir:

$$
\hat{k} = \arg\max_{k} f_k(\mathbf{x})
$$

![One-vs-rest: 1 vs 2&3, 2 vs 1&3, 3 vs 1&2 ve max_k f_k(x) bölgeleri](fig/image144.png)

**Alternatif — one-vs-one:** Her sınıf çifti için bir sınıflandırıcı, toplam $K(K-1)/2$ tane; karar oylamayla verilir. scikit-learn'ün `SVC`'si içeride one-vs-one, `LinearSVC` one-vs-rest kullanır.

```python
>>> X = [[0], [1], [2], [3]]
>>> Y = [0, 1, 2, 3]
>>> clf = svm.SVC(decision_function_shape='ovo')
>>> clf.fit(X, Y)
SVC(decision_function_shape='ovo')
>>> dec = clf.decision_function([[1]])
>>> dec.shape[1] # 6 classes: 4*3/2 = 6
6
>>> clf.decision_function_shape = "ovr"
>>> dec = clf.decision_function([[1]])
>>> dec.shape[1] # 4 classes
4
```

> Kaynak: [1.4.1.1. Multi-class classification](https://scikit-learn.org/stable/modules/svm.html#multi-class-classification) — scikit-learn 1.10 User Guide

**Why not learn a multi-class SVM directly?**

- Pratikte doğrudan çok sınıflı bir SVM eğitmenin, ikili sınıflandırıcılarla çözülen yaklaşımlara göre çok az iyileştirme sağladığı ya da hiç sağlamadığı görülmüştür (Hsu & Lin, 2002); üstelik eğitimi daha pahalıdır.
- **Sonuç:** Doğrudan çok sınıflı SVM yerine ikili sınıflandırıcıları birleştirmek ("one-vs-rest" veya "one-vs-one") daha yaygın ve etkili bir yöntemdir.

### Sık yapılan hatalar / sınav tuzakları

- Margin $1/\lVert\mathbf{w}\rVert$ değil, iki margin çizgisi arası $2/\lVert\mathbf{w}\rVert$; margin'i maksimize etmek $\lVert\mathbf{w}\rVert^2$'yi minimize etmektir.
- $C$'nin yönü: büyük $C$ → dar margin, az hata toleransı (overfit riski); küçük $C$ → geniş margin. Regularization katsayısı $\lambda$ ile **ters** orantılı.
- RBF'te küçük $\sigma$ (= büyük `gamma`) → kNN benzeri, kıvrımlı boundary, overfitting.
- $0 < \xi_i \le 1$ yanlış sınıflandırma **değildir** (sadece margin violation); misclassification $\xi_i > 1$.
- Kernel trick feature'ları açıkça hesaplamaz; sadece $k(\mathbf{x}, \mathbf{x}')$ gerekir. Maliyet $N$'ye bağlıdır → çok büyük $N$'de kernel SVM yavaştır.
- Feature scaling yapmadan RBF SVM kullanmak.
- SVM skorları olasılık değildir (`probability=True` ek bir Platt scaling CV'si çalıştırır).

### Endüstride

- `sklearn.svm.SVC` / `SVR` (libsvm, kernel'li), `LinearSVC` (liblinear, büyük ve sparse veri — ör. TF-IDF metin sınıflandırma), `SGDClassifier(loss="hinge")` (online/çok büyük veri).
- Büyük $N$'de kernel yaklaştırma: `sklearn.kernel_approximation.Nystroem`, `RBFSampler` + linear model.
- Hinge loss ve max-margin fikri bugün de metric learning / ranking loss'larında (triplet margin loss) yaşıyor.

### Kaynaklar

- Cortes, C., Vapnik, V. (1995). Support-Vector Networks. *Machine Learning*, 20(3), 273–297. [DOI 10.1007/BF00994018](https://doi.org/10.1007/BF00994018)
- Boser, B. E., Guyon, I. M., Vapnik, V. N. (1992). A Training Algorithm for Optimal Margin Classifiers. *COLT '92*. [DOI 10.1145/130385.130401](https://doi.org/10.1145/130385.130401)
- Hsu, C.-W., Lin, C.-J. (2002). A Comparison of Methods for Multiclass Support Vector Machines. *IEEE Trans. Neural Networks*, 13(2). [DOI 10.1109/72.991427](https://doi.org/10.1109/72.991427)
- Bishop, C. M. (2006). *Pattern Recognition and Machine Learning* — Bölüm 6 (kernel methods), §7.1 (maximum margin classifiers, overlapping class distributions, multiclass SVMs). [Açık erişim PDF sayfası](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)
- Hastie, Tibshirani, Friedman — *ESL*, Bölüm 12 (Support Vector Machines and Flexible Discriminants). [Açık erişim](https://hastie.su.domains/ElemStatLearn/)
- Zisserman, A. — Oxford C19 Machine Learning lecture notes (SVM dersleri; bu haftanın slayt figürlerine benzer içerik). [Ders sayfası](https://www.robots.ox.ac.uk/~az/lectures/ml/)
- scikit-learn User Guide: [Support Vector Machines](https://scikit-learn.org/stable/modules/svm.html)

## Week 8 — Introduction to Neural Networks

**Bu bölümde:**

- Biyolojik nöron → artificial neuron; feed-forward vs recurrent network'ler
- Perceptron ile Boolean fonksiyonlar (AND, OR, NOT, XNOR), XOR problemi, perceptron learning rule ve batch perceptron
- Gradient descent, multilayer perceptron, forward propagation ve backpropagation (sayısal örneklerle)
- Activation function'lar (sigmoid, tanh, ReLU, Leaky ReLU, ELU), binary/categorical cross-entropy ve softmax
- CNN: convolution, padding, stride, pooling, parametre hesabı; LeNet-5, AlexNet, VGG, GoogLeNet, ResNet
- Data augmentation, transfer learning, Vision Transformer, CLIP ve dimensionality reduction yöntemleri

### Biological Inspiration

- Brain functions occur as the result of the **firing of neurons**.
- Neurons connect to each other through **synapses**, which propagate the action potential (electrical impulses) by releasing **neurotransmitters**.
- Synapses can be **excitatory** (potential increasing) or **inhibitory** (potential decreasing), and they have varying activation thresholds.
- Learning occurs as a result of the synapses' **plasticity**: they exhibit long-term changes in connection strength.
- There are about $10^{11}$ neurons and about $10^{14}$ synapses in the human brain.

### Artificial Neuron

Bu artificial neuron, biyolojik nöronların çalışma prensiplerinden ilham alır: girişler ağırlıklandırılır, toplanır ve bir activation function uygulanarak nihai çıktı belirlenir.

| Biyolojik nöron | Yapay karşılığı |
|---|---|
| **Dendrites:** giriş sinyallerini alır | Girişler $x_1, \dots, x_n$ |
| **Synapse gücü** | Ağırlıklar $w_1, \dots, w_n$ |
| **Nucleus / cell body:** sinyalleri birleştirir | Toplama $n_i$ + bias |
| **Axon:** sinyali cell body'den axon terminals'a iletir | Activation $f(n_i)$ |
| **Axon terminals:** sinyali synapse'ler aracılığıyla diğer nöronlara iletir | Çıktı $o_i$, sonraki katmanın girişi |

- **Bias terimi:** girişlerin ağırlıklı toplamına eklenen sabit bir değer.
- **Toplama işlemi:** girişlerin ağırlıklarla çarpımı toplanır:

$$
n_i = w_1 x_1 + w_2 x_2 + \dots + w_n x_n + b_i
$$

- **Activation function:** toplamın sonucuna uygulanan non-linear fonksiyon (ör. sigmoid, ReLU).
- **Çıktı:** $o_i = f(n_i)$

![Yaygın activation function'lar: tanım ve grafikler](fig/image146.png)

### Network Structures

- **Feed-forward networks**
  - **Tanım:** İç durumu (state) olmayan ağlar; belirli bir fonksiyonu uygular. Veri girişten çıkışa doğru **tek yönlü** hareket eder.
  - **Örnekler:**
    - **Single-layer perceptron:** tek katmanlı yapay sinir ağı.
    - **Multi-layer perceptron:** giriş, gizli (hidden) ve çıkış katmanlarına sahip çok katmanlı ağ.
- **Recurrent networks**
  - **Tanım:** Geçmiş bilgiyi veya bir durumu tutabilen ağlar; nöronlar arasındaki bağlantılar **döngü** içerir.
  - **Özellik:** Zaman içindeki (sıralı) veriyi işler ve önceki durumların hatırlanmasını sağlar.

![Feed-forward vs recurrent network](fig/image147.png)

### Representing Boolean Functions

**Çalışma şekli:** Giriş değerleri ağırlıklarla çarpılır ve bias eklenir. Toplam bir eşiği (0) aşarsa çıkış 1, aksi hâlde 0 olur (step ya da $\sigma$ ile: büyük pozitif → $\approx 1$, büyük negatif → $\approx 0$).

![AND, OR, NOT ve (NOT x1) AND (NOT x2) perceptron'ları](fig/image148.png)

1. **AND** — Her iki giriş 1 olduğunda çıkış 1. Ağırlıklar: $x_1{:}\,+20$, $x_2{:}\,+20$, bias $-30$.

| $x_1$ | $x_2$ | Hesap | Çıkış |
|---|---|---|---|
| 1 | 1 | $20 + 20 - 30 = 10$ | 1 |
| 1 | 0 | $20 + 0 - 30 = -10$ | 0 |
| 0 | 1 | $0 + 20 - 30 = -10$ | 0 |
| 0 | 0 | $0 + 0 - 30 = -30$ | 0 |

2. **OR** — Girişlerden en az biri 1 olduğunda çıkış 1. Ağırlıklar: $x_1{:}\,+20$, $x_2{:}\,+20$, bias $-10$.
   - $x_1=1, x_2=0$: $20 + 0 - 10 = 10$ → 1
   - $x_1=0, x_2=0$: $0 + 0 - 10 = -10$ → 0
3. **NOT** — Girişin tersi alınır. Ağırlık: $x_1{:}\,-20$, bias $+10$.
   - $x_1=1$: $-20 + 10 = -10$ → 0
   - $x_1=0$: $0 + 10 = 10$ → 1
4. **(NOT $x_1$) AND (NOT $x_2$)** — Girişlerin terslerinin AND'i (yani NOR). Ağırlıklar: $x_1{:}\,-20$, $x_2{:}\,-20$, bias $+10$.
   - $x_1=0, x_2=0$: $(0)(-20) + (0)(-20) + 10 = 10$ → 1
   - Diğer tüm durumlarda toplam $\leq -10$ → 0

### Feed Forward Example

- **Input layer:** $a_1$ ve $a_2$ giriş değerleri.
- **Hidden layer:** iki düğüm (3 ve 4); gelen ağırlıklı toplamlar:

$$
a_3 = g(W_{1,3}\,a_1 + W_{2,3}\,a_2), \qquad a_4 = g(W_{1,4}\,a_1 + W_{2,4}\,a_2)
$$

- **Output layer:** tek çıkış düğümü (5):

$$
a_5 = g(W_{3,5}\,a_3 + W_{4,5}\,a_4)
$$

![Feed forward örnek ağı: 1, 2 → 3, 4 → 5](fig/image149.png)

**Sayısal örnek** ($g$ = identity alınarak): girişler $a_1 = 2$, $a_2 = 3$; ağırlıklar $W_{1,3} = 1$, $W_{2,3} = 2$, $W_{1,4} = 3$, $W_{2,4} = 1$, $W_{3,5} = 2$, $W_{4,5} = 1$.

- $a_3 = 1 \times 2 + 2 \times 3 = 8$
- $a_4 = 3 \times 2 + 1 \times 3 = 9$
- $a_5 = 2 \times 8 + 1 \times 9 = 16 + 9 = 25$

### Perceptronların İfade Yeteneği

- Bir perceptron, step function kullanarak bir **linear separator** oluşturur: girişlerin ağırlıklı toplamı eşiği aşarsa 1, aksi hâlde 0 verir.
- Matematiksel olarak:

$$
h(\mathbf{x}) = \begin{cases} 1 & \text{if } \sum_j w_j x_j > 0 \\ 0 & \text{otherwise} \end{cases}
$$

- AND, OR, NOT, majority vb. fonksiyonları temsil edebilir — **ama XOR'u edemez**.

![AND / OR / NOT için perceptron ağırlıkları; XOR'da tek doğru yok](fig/image150.png)

**XOR fonksiyonu ve problemi:**

- **XOR (exclusive or):** girişler farklı olduğunda çıktı 1, aynı olduğunda 0.
- Tek bir perceptron XOR'u temsil **edemez**.
- **Sebep:** XOR **lineer olarak ayrılamaz** — tek bir doğru ile dört noktayı iki sınıfa ayırmak mümkün değildir.
- **Çözüm:** Katman eklemek. Örneğin XNOR = (AND) OR ((NOT $x_1$) AND (NOT $x_2$)) iki katmanla yazılır (Andrew Ng örneği):

![XNOR: AND ve NOR gizli birimleri + OR çıkışı](fig/image151.png)

| $(x_1, x_2)$ | "in I" (AND): $-30 + 20x_1 + 20x_2$ | "in III" (NOR): $10 - 20x_1 - 20x_2$ | Çıkış (OR): $-10 + 20\,a_I + 20\,a_{III}$ |
|---|---|---|---|
| (0,0) | $-30 < 0$ → 0 | $10 > 0$ → 1 | $-10 + 0 + 20 = 10 > 0$ → **1** |
| (0,1) | $-10 < 0$ → 0 | $-10 < 0$ → 0 | $-10 < 0$ → **0** |
| (1,0) | $-10 < 0$ → 0 | $-10 < 0$ → 0 | $-10 < 0$ → **0** |
| (1,1) | $10 > 0$ → 1 | $-30 < 0$ → 0 | $-10 + 20 + 0 = 10 > 0$ → **1** |

- Gizli katman giriş uzayını yeniden temsil eder: (0,0) ve (1,1) "I veya III" bölgesine düşer → XNOR; çıkışı tersine çevirirsek XOR.

```python
>>> from sklearn.linear_model import Perceptron
>>> from sklearn.preprocessing import PolynomialFeatures
>>> import numpy as np
>>> X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
>>> y = X[:, 0] ^ X[:, 1]
>>> y
array([0, 1, 1, 0])
>>> X = PolynomialFeatures(interaction_only=True).fit_transform(X).astype(int)
>>> X
array([[1, 0, 0, 0],
       [1, 0, 1, 0],
       [1, 1, 0, 0],
       [1, 1, 1, 1]])
>>> clf = Perceptron(fit_intercept=False, max_iter=10, tol=None,
...                  shuffle=False).fit(X, y)
>>> clf.predict(X)
array([0, 1, 1, 0])
>>> clf.score(X, y)
1.0
```

> Kaynak: [1.1. Linear Models — Polynomial regression: extending linear models with basis functions](https://scikit-learn.org/stable/modules/linear_model.html) — scikit-learn 1.10 User Guide (ardışık doctest hücreleri birleştirildi). Tek perceptron XOR'u ham girişlerle çözemez; $x_1 x_2$ feature'ı eklenince lineer ayrılabilir olur (Week 7'deki feature map fikri).

### Multilayer Perceptrons (MLPs)

- Birden fazla katmana sahip yapay sinir ağlarıdır.
- Katmanlar genellikle **fully connected**'dır: her nöron bir önceki katmandaki tüm nöronlarla bağlantılıdır.
- **Input units:** giriş verisini temsil eder; her birime $a_k$ denir.
- **Hidden units:** giriş birimlerinden gelen veriyi işler; gizli nöronlara $a_j$ denir. Girişten gizli katmana ağırlıklar $W_{kj}$.
- **Output units:** ağın son çıktısını oluşturur, gizli birimlerden gelen veriyi kullanır; nöronlar $a_i$, gizliden çıkışa ağırlıklar $W_{ji}$.
- **Özellikler:**
  - Hidden unit sayısı genellikle deneme-yanılma (validation) ile belirlenir.
  - Ağırlıklar $W$ öğrenme sırasında **backpropagation** ile ayarlanır.
- **Avantajı:** Non-linear problemleri çözebilir; XOR gibi tek perceptron'un çözemediği problemleri çözer.
- **Çalışma mantığı:** Girişler gizli katmana aktarılır → gizli nöronlar girişleri ağırlıklarla çarpar, toplar, activation'dan geçirir → sonuçlar çıkış katmanına aktarılır ve son çıktı oluşur.

### Perceptron Öğrenme Kuralı

$$
\boldsymbol\theta \leftarrow \boldsymbol\theta + \alpha\,(y - h(\mathbf{x}))\,\mathbf{x}
$$

Sezgisel kurallara eşdeğerdir:

- Çıktı **doğruysa** ağırlıkları değiştirme ($y - h = 0$).
- Çıktı **düşükse** ($h(\mathbf{x}) = 0$, $y = 1$): değeri 1 olan tüm girdiler için ağırlıkları **artır**.
- Çıktı **yüksekse** ($h(\mathbf{x}) = 1$, $y = 0$): değeri 1 olan tüm girdiler için ağırlıkları **azalt**.

**Perceptron convergence theorem:** Eğitim verisiyle tutarlı bir ağırlık seti varsa (yani veri lineer olarak ayrılabilirse), perceptron öğrenme algoritması sonlu adımda yakınsar (Rosenblatt, 1962; Novikoff, 1962). Minsky & Papert (1969) ise tek katmanlı perceptron'un XOR gibi ayrılamayan fonksiyonları öğrenemeyeceğini göstermiştir.

### Batch Perceptron

Eğitim verisi $\{(\mathbf{x}^{(i)}, y^{(i)})\}_{i=1}^{n}$; $\mathbf{x}^{(i)}$: $i$'nci örnek, $y^{(i)} \in \{+1, -1\}$: etiketi.

```text
Let θ ← [0, 0, ..., 0]
Repeat:
    Let Δ ← [0, 0, ..., 0]
    for i = 1 ... n do
        if y(i) · x(i)·θ ≤ 0           // prediction for i-th instance is incorrect
            Δ ← Δ + y(i) · x(i)
    Δ ← Δ / n                           // compute average update
    θ ← θ + α Δ
Until ||Δ||₂ < ε
```

- **Başlangıç:** $\boldsymbol\theta = \mathbf{0}$.
- **Ağırlık güncellemesi için toplama:** her epoch'ta $\boldsymbol\Delta = \mathbf{0}$ ile başla.
- **Her eğitim örneğini kontrol et:** tahmin yanlışsa ($y^{(i)}\,\mathbf{x}^{(i)T}\boldsymbol\theta \leq 0$) $\boldsymbol\Delta \leftarrow \boldsymbol\Delta + y^{(i)}\mathbf{x}^{(i)}$.
- **Ortalama güncelleme:** $\boldsymbol\Delta \leftarrow \boldsymbol\Delta / n$.
- **Ağırlık vektörünü güncelle:** $\boldsymbol\theta \leftarrow \boldsymbol\theta + \alpha\boldsymbol\Delta$ ($\alpha$: learning rate, genellikle 1).
- **Durdurma koşulu:** $\lVert\boldsymbol\Delta\rVert_2 < \epsilon$ (güncelleme çok küçükse dur).
- **En basit durum:** $\alpha = 1$ ve $\boldsymbol\Delta$ normalize edilmezse **fixed-increment perceptron** elde edilir.
- **Epoch:** dış döngünün her tam geçişi; her epoch tüm eğitim verisinin bir kez kullanıldığı bir güncelleme turudur.

> Not: bu pseudo-code notun figüründen (image152) aktarıldı; kütüphane kodu değildir.

### Gradient Descent

1. **Lineer regresyon denklemi:** $f(x) = mx + b$ — $m$: eğim (slope), $b$: y eksenini kestiği nokta (bias / intercept), $x$: girdi, $f(x)$: tahmin.
2. **Hata fonksiyonu:** tahmin ile gerçek değer arasındaki farkın karesi: $\text{error} = (y - mx - b)^2$; tüm veri için ortalama: $E = \frac{1}{N}\sum_i (y_i - (mx_i + b))^2$.
3. **Gradyan hesabı:** Gradient descent, hata fonksiyonunun türevini kullanarak parametreleri günceller. Notta $\sum_i x_i\,(y_i - f(x_i))$ ifadesi var: bu, $m$ için **negatif** gradyanın (sabit çarpan hariç) yönüdür — her noktanın tahmin hatasının $x$ ile ağırlıklandırılmış toplamı.
4. **Parametre güncellemesi:** $w \leftarrow w + \eta\sum_i x_i\,(y_i - f(x_i))$ — hatayı azaltan yönde ($w$: $m$ ya da $b$, $\eta$: learning rate).
5. **Türevler ile parametre güncellemesi:**

$$
\frac{\partial E}{\partial m} = \frac{2}{N}\sum_{i}-x_i\left(y_i - (mx_i + b)\right),
\qquad
\frac{\partial E}{\partial b} = \frac{2}{N}\sum_{i}-\left(y_i - (mx_i + b)\right)
$$

6. **Genel güncelleme kuralı:**

$$
\beta_j \leftarrow \beta_j - \eta\,\frac{\partial E}{\partial \beta_j}
$$

   - $\beta_j$: $j$'inci parametre, $\partial E/\partial\beta_j$: hatanın ona göre türevi, $\eta$: learning rate. (4. maddedeki "+" ile bu "−" aynı şeydir: negatif gradyan yönüne gidiyoruz.)

**Örnek:** $f(x_1, x_2) = x_1^2 + 2x_1x_2 + 2x_2^2 + x_1$ ve rastgele başlangıç $\mathbf{x}(0) = [0.5,\ 0.5]^T$.

- $\nabla f = \left(2x_1 + 2x_2 + 1,\;\; 2x_1 + 4x_2\right)$ → $\nabla f(\mathbf{x}(0)) = (3,\ 3)$.
- $\eta = 0.1$ alınırsa: $\mathbf{x}(1) = \mathbf{x}(0) - 0.1\,(3, 3) = (0.2,\ 0.2)$; $f$ değeri $1.75$'ten $0.4$'e iner. Adımlar tekrarlandıkça minimuma ($\nabla f = 0$ → $x_1 = -1$, $x_2 = 0.5$, $f = -0.5$) yaklaşılır.
- (Notta sadece başlangıç verilmişti; adım hesabı ve $\eta = 0.1$ seçimi açıklama amaçlı eklendi.)

### Çok Katmanlı Perceptron ve Forward Propagation

- Çok katmanlı perceptron'larda **gizli katman** adı verilen bir veya daha fazla katman olabilir; bu katmanlar dışarıdan gözlemlenemez.
- Aktivasyonlar yalnızca bir katmandan **bir sonraki** katmana iletilir.
- Katmanlar: input layer (solda), hidden layer 1 ve hidden layer 2 (ortada), output layer (sağda).

![4 katmanlı MLP: a(1) … a(4)](fig/image154.png)

**Forward propagation:** Etiketli bir eğitim örneği $(\mathbf{x}, y)$ için ağın çıktısını hesaplama süreci:

$$
\begin{aligned}
\mathbf{a}^{(1)} &= \mathbf{x} \\
\mathbf{z}^{(2)} &= \Theta^{(1)}\mathbf{a}^{(1)}, & \mathbf{a}^{(2)} &= g(\mathbf{z}^{(2)}) \;\;(\text{+ bias } a_0^{(2)}) \\
\mathbf{z}^{(3)} &= \Theta^{(2)}\mathbf{a}^{(2)}, & \mathbf{a}^{(3)} &= g(\mathbf{z}^{(3)}) \;\;(\text{+ bias } a_0^{(3)}) \\
\mathbf{z}^{(4)} &= \Theta^{(3)}\mathbf{a}^{(3)}, & \mathbf{a}^{(4)} &= g(\mathbf{z}^{(4)}) = h_\Theta(\mathbf{x})
\end{aligned}
$$

- Girdi katmanındaki aktivasyonlar doğrudan girdiye eşittir; her katmanda ağırlık matrisi $\Theta^{(l)}$ önceki aktivasyonlarla çarpılır, activation $g$ uygulanır ve (gerekirse) bias eklenir; son katman ağın çıktısıdır.

**İleri yönlü geçiş aşamaları (tek gizli katmanlı örnek):**

1. **Girdi katmanı** $(x_1, x_2)$: ağın ilk katmanı.
2. **Gizli katman** $(h_1, h_2)$: girdiler ağırlıklarla ($\theta_h$) çarpılır ve activation'dan geçirilir: $h_1 = f(x_1, x_2, \theta_{h1})$, $h_2 = f(x_1, x_2, \theta_{h2})$.
3. **Çıkış katmanı** $(f)$: gizli aktivasyonlar ağırlıklarla ($\theta_f$) çarpılarak çıkış hesaplanır: $f = f(h_1, h_2, \theta_f)$.
4. **Kayıp fonksiyonu** $(L)$: tahmin $f$ ile gerçek değer $y$ arasındaki fark.

![Forward (kırmızı) ve backward (kesikli) geçiş: x → h → f → L](fig/image156.png)

**Kayıp fonksiyonu** (tek gizli katmanlı ağ):

$$
L(\mathbf{x}, y, \theta) = \frac{1}{2}\left(y - U^T\phi(W^T\mathbf{x})\right)^2
$$

- $\mathbf{x}$: girdi vektörü; $y$: gerçek değer; $W$: girdiden gizli katmana ağırlıklar; $U$: gizliden çıkışa ağırlıklar; $\phi$: activation (ör. sigmoid veya ReLU).

**Sayısal örnek — forward pass:**

- Girdiler: $x_1 = 1$, $x_2 = 2$
- Ağırlıklar: $W = \begin{bmatrix} 0.5 & 0.3 \\ 0.7 & 0.9 \end{bmatrix}$ (satır $j$: $h_j$'ye giden ağırlıklar), $U = [0.6,\ 0.8]$
- Activation: ReLU, $\phi(z) = \max(0, z)$; gerçek değer $y = 5$

1. **Girdi → gizli katman:**

$$
\mathbf{z}_h = W\mathbf{x} = \begin{bmatrix} 0.5 & 0.3 \\ 0.7 & 0.9 \end{bmatrix}\begin{bmatrix} 1 \\ 2 \end{bmatrix} = \begin{bmatrix} 0.5(1) + 0.3(2) \\ 0.7(1) + 0.9(2) \end{bmatrix} = \begin{bmatrix} 1.1 \\ 2.5 \end{bmatrix},
\qquad
\mathbf{h} = \phi(\mathbf{z}_h) = \begin{bmatrix} \max(0, 1.1) \\ \max(0, 2.5) \end{bmatrix} = \begin{bmatrix} 1.1 \\ 2.5 \end{bmatrix}
$$

2. **Gizli → çıkış:** $z_f = U^T\mathbf{h} = 0.6(1.1) + 0.8(2.5) = 0.66 + 2.0 = 2.66$
3. **Kayıp:** $L = \frac{1}{2}(y - z_f)^2 = \frac{1}{2}(5 - 2.66)^2 = \frac{1}{2}(2.34)^2 \approx 2.7378$

### Backpropagation

**Mantığı:**

- **Her gizli düğüm $j$'nin sorumluluğu:** Gizli katmandaki her düğüm, bağlı olduğu çıkış düğümlerindeki toplam hatanın bir kısmından sorumludur; bu pay, düğümün çıkışa bağlandığı ağırlıklar üzerinden hesaplanır.
- **Hata değeri paylaştırılır:** $\delta_j^{(l)}$ her bağlantı ağırlığının gücüne göre bölünür: gizli düğüm ile çıkış düğümü arasındaki bağlantı ne kadar güçlüyse o düğümün hataya katkısı o kadar büyüktür.
- **Hata geriye doğru yayılır:** Hesaplanan hata gizli katmanlardan önceki katmanlara "geri yayılır"; böylece her katmandaki düğümlerin hata değerleri bulunur ve bu değerler ağırlıkları güncellemek için kullanılır (Rumelhart, Hinton & Williams, 1986).

**Zincir kuralı (chain rule):**

1. **Hata fonksiyonu** $L$ çıkış katmanında hesaplanır.
2. **Çıkıştan gizli katmana geri yayılım:** zincir kuralıyla $L$'nin girişlere göre türevi:

$$
\frac{\partial L}{\partial x_1} = \frac{\partial L}{\partial f}\left(\frac{\partial f}{\partial h_1}\frac{\partial h_1}{\partial x_1} + \frac{\partial f}{\partial h_2}\frac{\partial h_2}{\partial x_1}\right),
\qquad
\frac{\partial L}{\partial x_2} = \frac{\partial L}{\partial f}\left(\frac{\partial f}{\partial h_1}\frac{\partial h_1}{\partial x_2} + \frac{\partial f}{\partial h_2}\frac{\partial h_2}{\partial x_2}\right)
$$

3. **Yorumu:**
   - $\partial L/\partial f$: çıkıştaki hata katkısı.
   - $\partial f/\partial h_1$, $\partial f/\partial h_2$: gizli aktivasyonların çıkış üzerindeki etkisi.
   - $\partial h_1/\partial x_1$, $\partial h_2/\partial x_1$: girişten gizli katmana bağlantıların türevleri.
- **Türevlerin paylaşımı:** Bu türevler aynı anda farklı yollar için kullanılır: $x_1 \to h_1 \to f \to L$ yolunda hesaplanan $\partial L/\partial f$ ve $\partial f/\partial h_j$, $x_2 \to h_2 \to f \to L$ yolunda da **tekrar kullanılır** — backprop'u verimli yapan budur.

**Sayısal örnek — backward pass** (önceki örneğin devamı, $L \approx 2.7378$):

- Hata katkısı: $\dfrac{\partial L}{\partial f} = -(y - f) = -(5 - 2.66) = -2.34$
- $\dfrac{\partial f}{\partial h_1} = U_1 = 0.6$, $\dfrac{\partial f}{\partial h_2} = U_2 = 0.8$
- ReLU aktif olduğu için ($z > 0$, türev 1): $\dfrac{\partial h_1}{\partial x_1} = 0.5$, $\dfrac{\partial h_2}{\partial x_1} = 0.7$, $\dfrac{\partial h_1}{\partial x_2} = 0.3$, $\dfrac{\partial h_2}{\partial x_2} = 0.9$

$$
\frac{\partial L}{\partial x_1} = (-2.34)\left((0.6)(0.5) + (0.8)(0.7)\right) = -2.34\,(0.3 + 0.56) = -2.34 \cdot 0.86 = -2.0124
$$

$$
\frac{\partial L}{\partial x_2} = (-2.34)\left((0.6)(0.3) + (0.8)(0.9)\right) = -2.34\,(0.18 + 0.72) = -2.34 \cdot 0.9 = -2.106
$$

- Not: eğitimde asıl ihtiyacımız **ağırlıklara** göre türevlerdir; aynı zincirle ör. $\dfrac{\partial L}{\partial U_1} = \dfrac{\partial L}{\partial f}\,h_1 = -2.34 \times 1.1 = -2.574$ ve $\dfrac{\partial L}{\partial W_{11}} = \dfrac{\partial L}{\partial f}\,U_1\,\phi'(z_{h1})\,x_1 = -2.34 \times 0.6 \times 1 \times 1 = -1.404$.

**Katmanlı gösterim ($\delta$ notasyonu):**

![Backprop: δ2(2) = Θ12(2) δ1(3) + Θ22(2) δ2(3)](fig/image164.png)

1. **Girdi katmanı:** $x_1$, $x_2$ ve bias $+1$ (her katmanda sabit eklenen değer).
2. **Gizli katman 1** ($\mathbf{z}^{(2)} \to \mathbf{a}^{(2)}$): $z_1^{(2)}, z_2^{(2)}$ hesaplanır, aktivasyonlar $a_1^{(2)}, a_2^{(2)}$.
3. **Gizli katman 2** ($\mathbf{z}^{(3)} \to \mathbf{a}^{(3)}$): aktivasyonlar bir sonraki katmana iletilir.
4. **Çıkış katmanı** ($\mathbf{z}^{(4)} \to \mathbf{a}^{(4)}$): $a_1^{(4)}$ ağın çıktısı; gerçek $y$ ile farkı hata olarak hesaplanır.
5. **Hata hesabı ($\delta$):** $\delta_j^{(l)}$ = "error" of node $j$ in layer $l$; formally

$$
\delta_j^{(l)} = \frac{\partial}{\partial z_j^{(l)}}\text{cost}(\mathbf{x}_i)
$$

   Her düğümün hatası bir sonraki katmandaki bağlantı ağırlıkları üzerinden geri taşınır:

$$
\delta_2^{(2)} = \left(\Theta_{12}^{(2)}\,\delta_1^{(3)} + \Theta_{22}^{(2)}\,\delta_2^{(3)}\right) g'(z_2^{(2)}),
\qquad
\boldsymbol\delta^{(l)} = \left(\Theta^{(l)}\right)^T\boldsymbol\delta^{(l+1)} \odot g'(\mathbf{z}^{(l)})
$$

   (Slayttaki sezgisel gösterimde $g'(z)$ çarpanı yazılmamış; formal hâlde gereklidir. Sigmoid için $g'(z) = a(1-a)$.)
6. **Kayıp fonksiyonu (cost):** sınıflandırmada **log loss**:

$$
\text{cost}(\mathbf{x}_i) = -\left[y_i\log h_\Theta(\mathbf{x}_i) + (1 - y_i)\log\left(1 - h_\Theta(\mathbf{x}_i)\right)\right]
$$

PyTorch bu zincir kuralı hesabını **autograd** ile otomatik yapar:

```python
import torch

x = torch.ones(5)  # input tensor
y = torch.zeros(3)  # expected output
w = torch.randn(5, 3, requires_grad=True)
b = torch.randn(3, requires_grad=True)
z = torch.matmul(x, w)+b
loss = torch.nn.functional.binary_cross_entropy_with_logits(z, y)

loss.backward()
print(w.grad)
print(b.grad)
```

> Kaynak: [Automatic Differentiation with torch.autograd](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html) — PyTorch Tutorials 2.15 (iki hücre birleştirildi). `loss.backward()` hesap grafiğini geriye doğru dolaşıp `w.grad` = $\partial L/\partial w$, `b.grad` = $\partial L/\partial b$'yi doldurur.

### Activation Functions

**Sigmoid**

$$
\sigma(x) = \frac{1}{1 + e^{-x}}
$$

![Sigmoid](fig/image166.png)

- **Özellikleri:** Girdiyi $(0, 1)$ aralığına sıkıştırır. Bir nöronun "doymuş ateşleme oranı" (saturating firing rate) olarak yorumlanabildiği için tarihsel olarak popülerdir.
- **3 temel problem:**
  1. **Doymuş nöronlar gradyanları öldürür (vanishing gradient):** Türev büyük/küçük girdilerde sıfıra çok yaklaşır; gradyanlar geri yayılım sırasında sıfıra yaklaşır ve ağırlıklar güncellenemez.
  2. **Çıktılar sıfır merkezli değildir:** Çıktılar 0 ile 1 arasında, sıfır etrafında dengeli değil; ağırlık güncellemeleri hep aynı işaretli olur (zig-zag), öğrenme yavaşlar.
  3. **Hesaplama maliyeti yüksektir:** $e^{-x}$ hesaplaması büyük ağlarda pahalıdır.
- **Türevi:** $\sigma'(x) = \sigma(x)\,(1 - \sigma(x))$ — maksimumu $x=0$'da $0.25$; türev girdiye bağlı olarak çok küçülebilir ve ağ derinleştikçe gradyanlar kaybolur (çarpım hâlinde $\leq 0.25^L$).
- **Örnek:** $x = 2$: $\sigma(2) = \dfrac{1}{1 + e^{-2}} \approx \dfrac{1}{1 + 0.135} \approx 0.88$; $\sigma'(2) = 0.88\,(1 - 0.88) = 0.88 \cdot 0.12 \approx 0.105$.
- **Sonuç:** Sigmoid sıkıştırma yeteneği sayesinde kullanışlı (özellikle binary çıkış katmanında), ama gizli katmanlarda yerini ReLU gibi alternatiflere bırakmıştır.

**tanh**

$$
\tanh(x) = \frac{e^x - e^{-x}}{e^x + e^{-x}}, \qquad \frac{d}{dx}\tanh(x) = 1 - \tanh^2(x)
$$

- Sayıları $[-1, 1]$ aralığına sıkıştırır.
- **Sıfır merkezlidir (zero-centered):** çıktıların ortalaması sıfıra yakındır; ağırlık güncellemelerinde denge sağlar, öğrenmeyi hızlandırır.
- **Doyma (saturated regions):** girdi çok büyük/küçük olduğunda türev sıfıra yaklaşır → vanishing gradient hâlâ var.
- Türevin maksimumu 1'dir ($x=0$'da); $\lvert x\rvert$ büyüdükçe sıfıra yaklaşır.

**ReLU (Rectified Linear Unit)**

$$
f(x) = \max(0, x)
$$

- **Özellikleri:**
  1. **Pozitif bölgede doymaz:** $x > 0$ için türev 1 → gradyan kaybolmaz.
  2. **Hesaplama olarak verimli:** üstel hesap yok, sadece eşik karşılaştırması.
  3. **Pratikte daha hızlı yakınsama:** sigmoid/tanh'a göre (AlexNet'te ~6 kat).

![4 katmanlı bir CNN'in CIFAR-10'da training error'ı: ReLU (düz çizgi) ve tanh (kesikli çizgi).](fig/paper_krizhevsky2012_fig1.png)

> Figür: Krizhevsky, Sutskever & Hinton (2012), *ImageNet Classification with Deep Convolutional Neural Networks*, Figure 1 — [NeurIPS açık PDF](https://proceedings.neurips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf)

Figürde ReLU'lu ağ %25 training error'a ~6 epoch'ta iniyor, aynı ağ tanh ile ~35 epoch'ta — "~6 kat daha hızlı" iddiasının kaynağı bu deney. Sebep yukarıdaki 1. madde: ReLU pozitif bölgede doymadığı için gradyan küçülmüyor.
- **Dezavantajları:**
  1. **Sıfır merkezli değildir:** çıktılar $[0, \infty)$.
  2. **Negatif değerler için gradyan sıfırdır:** $x < 0$'da $f = 0$, türev 0 → **"Dead ReLU"**: bir nöron negatif girişler yüzünden "ölür" ve artık güncellenmez.

**Leaky ReLU**

$$
f(x) = \max(0.01x,\ x), \qquad f'(x) = \begin{cases} 1, & x > 0 \\ 0.01, & x \leq 0 \end{cases}
$$

- **Doymaz:** pozitif bölgede ReLU gibi, türev 1.
- **Hesaplama olarak verimli:** basit bir maksimum.
- **Ölü ReLU problemini çözer:** negatifte küçük eğim ($0.01x$) olduğu için gradyan sıfır olmaz.
- **Hızlı yakınsama:** sigmoid ve tanh'a göre.
- Eğim öğrenilirse **PReLU** ($\alpha x$) adını alır.

**ELU (Exponential Linear Units)**

$$
f(x) = \begin{cases} x, & x > 0 \\ \alpha\,(e^x - 1), & x \leq 0 \end{cases}
\qquad
f'(x) = \begin{cases} 1, & x > 0 \\ \alpha e^x, & x \leq 0 \end{cases}
$$

- $x > 0$: doğrusal; $x \leq 0$: üstel eğri; $\alpha$ negatif bölgenin eğriliğini kontrol eder (genellikle $\alpha = 1$).
- **Özellikleri:** ReLU'nun tüm avantajları (pozitifte vanishing gradient yok); "ölü" nöron problemini çözer (negatifte türev sıfır değil); negatif bölgede küçük negatif çıktılarla **ortalamayı sıfıra yaklaştırır** → daha dengeli güncellemeler.
- **Hesaplama maliyeti:** negatif bölgede $e^x$ gerektiği için biraz yüksek.

| Activation | Aralık | Sıfır merkezli | Doyma / gradyan sorunu | Maliyet |
|---|---|---|---|---|
| Sigmoid | $(0, 1)$ | Hayır | İki uçta doyar | Yüksek ($e^x$) |
| tanh | $(-1, 1)$ | Evet | İki uçta doyar | Yüksek |
| ReLU | $[0, \infty)$ | Hayır | Negatifte 0 (dead ReLU) | Çok düşük |
| Leaky ReLU | $(-\infty, \infty)$ | Yaklaşık | Yok | Çok düşük |
| ELU | $(-\alpha, \infty)$ | Yaklaşık | Negatifte yavaşça doyar | Orta |

### Loss Functions: Binary Cross-Entropy

İkili sınıflandırma ağında:

- **Çıkış katmanı:** tek bir düğüm, activation olarak **sigmoid**.
- **Hedef değerler:** 1 = pozitif sınıf, 0 = negatif sınıf.
- **Kayıp fonksiyonu — Binary Cross-Entropy (log loss):**

$$
C = -\frac{1}{N}\sum_{i=1}^{N}\left[y_i\log p_i + (1 - y_i)\log(1 - p_i)\right]
$$

- $C$: ortalama kayıp (cost); $N$: örnek sayısı; $y_i$: gerçek etiket (1 veya 0); $p_i$: modelin tahmin ettiği olasılık (0–1 arası).

![Log loss, gerçek etiket = 1](fig/image173.png)

- **Yorumu:**
  1. **Hata büyüdükçe $C$ artar:** tahmin $p_i$ gerçek değerden uzaksa logaritmik kayıp büyük olur; ör. $y=1$ iken $p=0.1$ → kayıp çok yüksek.
  2. **Büyük hatalarda dik eğri:** grafikte $y=1$ iken $p$ küçüldükçe kayıp hızla (sonsuza doğru) artar; $p \to 1$ oldukça kayıp 0'a iner.

**Sayısal örnek** (doğal logaritma):

| Örnek | Gerçek etiket $y_i$ | Tahmin $p_i$ | Kayıp |
|---|---|---|---|
| 1 | 1 | 0.9 | $-\log(0.9) \approx 0.105$ |
| 2 | 0 | 0.3 | $-\log(1 - 0.3) = -\log(0.7) \approx 0.357$ |
| 3 | 1 | 0.2 | $-\log(0.2) \approx 1.609$ |

$$
C = \frac{0.105 + 0.357 + 1.609}{3} \approx 0.690
$$

### SoftMax Fonksiyonu

SoftMax, çok sınıflı sınıflandırmada kullanılan bir **çıkış katmanı** fonksiyonudur; modelin her sınıfa ait skorunu olasılığa dönüştürür. Bir giriş $\mathbf{x}$ için sınıf $k$'nın olasılığı:

$$
P(y = k \mid \mathbf{x}) = \frac{e^{z_k}}{\sum_{j=1}^{K} e^{z_j}}, \qquad z_j = \mathbf{w}_j^T\mathbf{x}, \qquad \sum_{k=1}^{K} P(y = k \mid \mathbf{x}) = 1
$$

- $z_k$: her sınıf için lineer skor (**logit**); $K$: sınıf sayısı; $e^{z_k}$: skorların üstel fonksiyonla büyütülmesi.

![Softmax katmanı: z_j = w_j^T x → olasılıklar (Berrin Yanıkoğlu)](fig/image178.png)

- **Şeklin açıklaması:**
  1. **Giriş katmanı:** $x_1, \dots, x_n$ ve bias.
  2. **Ağırlıklar $\mathbf{w}_j$:** her sınıf $j$ için bir ağırlık vektörü ile lineer skor $z_j = \mathbf{w}_j^T\mathbf{x}$.
  3. **SoftMax katmanı:** skorlar üstel fonksiyondan geçirilip toplamlarına bölünerek normalize edilir.
  4. **Olasılık dağılımı:** sağdaki grafikte sınıf olasılıkları (green, blue, purple, red); en yüksek olasılıklı sınıf modelin tahminidir.
- **SoftMax özellikleri:** çıkışlar 0–1 arasında ve toplamı 1 (olasılık dağılımı); sınıf tahmini = en yüksek olasılık; exponential küçük farkları büyüterek daha belirgin hâle getirir.
- $K = 2$ için softmax, sigmoid'e indirgenir.

### Categorical Cross-Entropy

$K > 2$ sınıflı problemlerde kullanılır. Bir örnek için:

$$
L = -\mathbf{y}\cdot\log(\hat{\mathbf{y}}) = -\sum_{i=1}^{n_{\text{out}}} y_i\log(\hat{y}_i)
$$

- $\mathbf{y}$: gerçek etiket vektörü (**one-hot encoding**); $\hat{\mathbf{y}}$: modelin olasılık vektörü (softmax çıktısı); $\log(\hat{\mathbf{y}})$: eleman bazında logaritma; "$\cdot$": dot product; $n_{\text{out}}$: çıkış sınıf sayısı.

$N$ örnek için ortalama kayıp (cost):

$$
J = -\frac{1}{N}\sum_{i=1}^{N}\mathbf{y}_i\cdot\log(\hat{\mathbf{y}}_i) = -\frac{1}{N}\sum_{i=1}^{N}\sum_{j=1}^{n_{\text{out}}} y_{ij}\log(\hat{y}_{ij})
$$

- $y_{ij}$: $i$'inci örneğin $j$'inci sınıfa ait gerçek etiketi (1 veya 0); $\hat{y}_{ij}$: tahmin edilen olasılık.
- **Mantığı:** one-hot olduğu için $y_{ij}$ sadece doğru sınıfta 1'dir; dolayısıyla toplamda yalnızca **doğru sınıfın** log-olasılığı kalır: $L = -\log\hat{y}_{\text{doğru}}$.

**PyTorch'ta MLP** (çıkışta softmax'ı `CrossEntropyLoss` kendisi uygular, model logit döndürür):

```python
class NeuralNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.flatten = nn.Flatten()
        self.linear_relu_stack = nn.Sequential(
            nn.Linear(28*28, 512),
            nn.ReLU(),
            nn.Linear(512, 512),
            nn.ReLU(),
            nn.Linear(512, 10),
        )

    def forward(self, x):
        x = self.flatten(x)
        logits = self.linear_relu_stack(x)
        return logits
```

```python
X = torch.rand(1, 28, 28, device=device)
logits = model(X)
pred_probab = nn.Softmax(dim=1)(logits)
y_pred = pred_probab.argmax(1)
print(f"Predicted class: {y_pred}")
```

> Kaynak: [Build the Neural Network](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html) — PyTorch Tutorials 2.15 (`model = NeuralNetwork().to(device)` tanımı aynı sayfada)

**scikit-learn'de MLP:**

```python
>>> from sklearn.neural_network import MLPClassifier
>>> X = [[0., 0.], [1., 1.]]
>>> y = [0, 1]
>>> clf = MLPClassifier(solver='lbfgs', alpha=1e-5,
...                     hidden_layer_sizes=(5, 2), random_state=1)
...
>>> clf.fit(X, y)
MLPClassifier(alpha=1e-05, hidden_layer_sizes=(5, 2), random_state=1,
              solver='lbfgs')
>>> clf.predict([[2., 2.], [-1., -2.]])
array([1, 0])
>>> [coef.shape for coef in clf.coefs_]
[(2, 5), (5, 2), (2, 1)]
```

> Kaynak: [1.17. Neural network models (supervised) — Classification](https://scikit-learn.org/stable/modules/neural_networks_supervised.html) — scikit-learn 1.10 User Guide (ardışık doctest hücreleri birleştirildi). `coefs_[l]` katman $l$'den $l+1$'e ağırlık matrisidir ($\Theta^{(l)}$); `alpha` L2 regularization.

### Convolutional Neural Networks (CNN)

**Convolution operatörü:** Sinyal işleme, görüntü işleme ve derin öğrenmede yaygın bir matematiksel işlem. Üç bileşen:

1. **Input image $f(x, y)$:** giriş görüntüsü, piksel değerlerinden oluşan bir matris.
2. **Kernel (filtre) $k(x, y)$:** küçük boyutlu bir matris (genellikle 3x3, 5x5); belirli bir işlemi uygular (ör. kenar tespiti, bulanıklaştırma).
3. **Output image $g(x, y)$:** convolution sonucunda elde edilen yeni görüntü.

$$
g(x, y) = \sum_{u}\sum_{v} k(u, v)\,f(x - u,\ y - v)
$$

- $g(x, y)$: çıkıştaki konum; $k(u, v)$: kernel değerleri; $f(x-u, y-v)$: giriş değerleri.
- Kernel görüntü üzerinde belirli bir kaydırma adımıyla (stride) dolaşır ve her konumda elemanların çarpımını toplar.
- Genel (sonsuz) tanımı: $(f * g)[x, y] = \sum_{n_1=-\infty}^{\infty}\sum_{n_2=-\infty}^{\infty} f[n_1, n_2]\,g[x - n_1,\ y - n_2]$.
- Not: Derin öğrenme kütüphaneleri pratikte kernel'i ters çevirmeden **cross-correlation** uygular ($f(x+u, y+v)$); kernel'ler öğrenildiği için fark etmez.

![5x5 giriş ve 3x3 kernel ile convolution örneği](fig/image183.png)

- **Örnek:** İşaretli $3 \times 3$ bölge $\begin{bmatrix} 6 & 7 & 7 \\ 3 & 0 & 1 \\ 4 & 3 & 2 \end{bmatrix}$ ve kernel $\begin{bmatrix} 0 & 0 & 0 \\ 1 & 0 & 1 \\ 0 & 0 & 0 \end{bmatrix}$ → eleman çarpımlarının toplamı $= 1 \cdot 3 + 1 \cdot 1 = 4$ (kernel simetrik olduğu için convolution ve cross-correlation aynı sonucu verir).

**Filtreler ve gizli katmanların rolü:**

- **Filtreler (convolutional kernels):** görüntünün **düşük seviyeli** özelliklerini (kenarlar, dokular) çıkararak başlar; bu genellikle ilk katmanlarda yapılır.
- **Gizli katmanlar:** daha fazla katman bu özellikleri **kombine ederek** daha karmaşık ve soyut temsiller oluşturur.
  - **Input layer:** görüntüyü alır, piksel değerlerini ağa besler.
  - **Hidden layer 1:** filtreler kenarları algılar (yatay, dikey, çapraz); filtre sayısı önemlidir, çünkü her filtre farklı bir kenar/doku türünü öğrenir.
  - **Hidden layer 2:** kombinasyonlar oluşturur — kenarları birleştirerek gözler, burun gibi ara seviye nesne parçalarını öğrenir; filtre sayısı artabilir.
  - **Hidden layer 3:** nesne modellerini oluşturur — yüzler, nesneler gibi büyük ve soyut temsiller.
  - **Output layer:** sınıflandırma yapar (ör. görüntü yüz mü, nesne mi).
- **Filtre sayısı – katman sayısı ilişkisi:** ilk katmanlarda az filtre (temel özellikler); orta ve sonraki katmanlarda filtre sayısı artar, çünkü önceki özellikleri birleştirerek daha karmaşık yapılar öğrenmek gerekir. **Filtre sayısı** bir katmanın ne kadar geniş bir özellik uzayını tarayabileceğini, **katman sayısı** bu özelliklerin ne kadar derinlemesine birleştirileceğini belirler.

**Bir convolution katmanında neler olur:**

1. **Giriş görüntüsü:** $32 \times 32 \times 3$ — $32 \times 32$ genişlik/yükseklik, 3 renk kanalı (RGB).
2. **Filtre:** $5 \times 5 \times 3$ — $5 \times 5$ uzaysal boyut; derinlik 3, giriş kanallarıyla eşleşir. **Filtre, girişin tüm derinliğini (3 kanal) kapsamak zorundadır.**
3. **Dot product:** filtre, girişin seçilen küçük bölgesi ile nokta çarpımı alır: $5 \times 5 \times 3 = 75$ boyutlu bir dot product + bias:

$$
y = \mathbf{w}^T\mathbf{x} + b
$$

   - $\mathbf{w}$: filtre ağırlıkları (75 değer), $\mathbf{x}$: $5 \times 5 \times 3$'lük bölge, $b$: bias. Sonuç **tek bir sayı**: o bölgenin filtreye benzerlik skoru.
4. **Activation map (feature map):** filtre görüntünün tüm bölgelerinde kayarak aynı işlemi tekrarlar ve bir **aktivasyon haritası** oluşur; çıktı girişten küçük olabilir.

**Örnek 1 — çıktı boyutu:** Giriş $32 \times 32 \times 3$, filtre $5 \times 5 \times 3$, filtre sayısı 5, stride 1, padding 0.

$$
O = \frac{N - F + 2P}{S} + 1 = \frac{32 - 5 + 2(0)}{1} + 1 = 28
$$

- $O$: çıktı boyutu, $N$: giriş boyutu, $F$: filtre boyutu, $P$: padding, $S$: stride.
- Her filtre için çıktı $28 \times 28$; 5 filtre olduğu için **5 kanallı** 3D çıktı: $28 \times 28 \times 5$.
- **Toplam hesaplama sayısı:** her bölge için $5 \times 5 \times 3 = 75$ çarpma-toplama; bölge sayısı $28 \times 28 = 784$; 5 filtre ile $75 \times 784 \times 5 = 294{,}000$ çarpma-toplama işlemi.

**Örnek 2:** Giriş $28 \times 28 \times 3$ olsaydı (aynı 5 filtre, stride 1, padding 0): $O = \frac{28 - 5 + 0}{1} + 1 = 24$ → çıktı $24 \times 24 \times 5$.

**Örnek 3 — art arda katmanlar:**

- Giriş $32 \times 32 \times 3$; **6 adet $5 \times 5 \times 3$ filtre** → her filtre bir activation map üretir → $(32 - 5) + 1 = 28$ → $28 \times 28 \times 6$. Activation map'ler üst üste dizilerek yeni bir "görüntü" oluşur. Bu katmanda ReLU kullanılır.
- İkinci conv katmanı: **10 adet $5 \times 5 \times 6$ filtre** (derinlik artık 6!) → $(28 - 5) + 1 = 24$ → $24 \times 24 \times 10$.
- Sonraki katmanlar: CONV, ReLU, ... — her katman uzaysal boyutu küçültürken derinliği artırır.

**Bir filtre, bir aktivasyon haritası:** Slayttaki örnekte 32 filtre var; her biri görüntüyü tarayarak kendi feature map'ini üretir. Yeşil kutudaki harita belirli bir deseni/kenarı yakalarken, mavi kutudaki harita belirli bir bölgede yüksek aktivasyon (güçlü eşleşme) gösterir — her harita farklı bir filtrenin bulduğu özelliği temsil eder. Filtre $5 \times 5$'lik bölgeyle eleman bazında çarpılır ve toplanır; bu her bölge için tekrarlanınca activation map elde edilir.

**Feature hierarchy ve Hubel & Wiesel:**

- **Low-level features:** ilk conv katmanlarında kenarlar, çizgiler, renk geçişleri.
- **Mid-level features:** düşük seviyeli özellikler birleştirilir: kavisler, daireler, nesne parçaları.
- **High-level features:** nesne seviyesinde özellikler (farlar, tekerlekler, yüzler).
- **Trainable classifier:** sondaki fully connected katmanlar bu özelliklerle sınıfı belirler (ör. "car").
- **Biyolojik karşılığı (Hubel & Wiesel, 1962):** görsel kortekste **simple cells** kenarları ve temel çizgileri, **complex cells** kenar kombinasyonlarını, **hyper-complex cells** nesne parçalarını ve tam nesneleri algılar; ayrıca **topographical mapping** vardır (komşu hücreler görüntünün komşu bölgelerine bakar). CNN'lerin hiyerarşik öğrenmesi bu yapıya doğrudan benzer.

![Hubel & Wiesel: topographical mapping ve featural hierarchy](fig/image197.png)

### Padding ve Stride

![Kenarlara 1 piksel sıfır dolgusu (zero-padding)](fig/image199.png)

- **Örnek:** Giriş $7 \times 7$, filtre $3 \times 3$, stride 1, 1 piksel zero-padding:

$$
\text{Output size} = \frac{N - F + 2P}{S} + 1 = \frac{7 - 3 + 2 \times 1}{1} + 1 = 7
$$

- **Sonuç:** çıktı $7 \times 7$ kalır; padding sayesinde kenarlardaki bilgi kaybolmaz ve orijinal boyut korunur.
- **Pratikte kenarlara sıfır dolgu yaygındır:** stride 1 ve $F \times F$ filtre için $(F-1)/2$ zero-padding uzaysal boyutu korur: $F = 3 \to P = 1$, $F = 5 \to P = 2$, $F = 7 \to P = 3$.

![2D discrete convolution: i = 5, k = 3, s = 2, p = 1](fig/image202.png)

- **Stride 2 örneği** (Dumoulin & Visin, 2016): $i = 5$, $k = 3$, $s = 2$, $p = 1$ → $O = \frac{5 - 3 + 2}{2} + 1 = 3$ → $3 \times 3$ çıktı.

**Örnek — çıkış hacmi:** Giriş $32 \times 32 \times 3$, **10 adet $5 \times 5$ filtre**, stride 1, padding 2:

$$
O = \frac{32 + 2 \times 2 - 5}{1} + 1 = 32 \;\Rightarrow\; 32 \times 32 \times 10
$$

**Filtre başına parametre:**

$$
\text{Parametre} = (\text{genişlik} \times \text{yükseklik} \times \text{derinlik}) + \text{bias} = (5 \times 5 \times 3) + 1 = 76
$$

- 10 filtre için toplam: $76 \times 10 = 760$ parametre (giriş boyutundan **bağımsız** — parameter sharing).

**1x1 convolution mantıklı bir yapıdır:**

- Giriş: $56 \times 56 \times 64$.
- Her filtre $1 \times 1 \times 64$: her uzaysal konumda 64 boyutlu bir dot product yapar; 32 filtre → çıktı $56 \times 56 \times 32$ (uzaysal boyut korunur, derinlik 64'ten 32'ye düşer).
- **Neden kullanılır?** Kanal sayısını azaltarak parametre ve hesaplama maliyetini düşürür; ReLU ile birlikte **non-linearity** ekler; derinlik boyunca çalışarak özellikleri birleştirir (GoogLeNet / ResNet bottleneck).

**Summary — Conv layer** (CS231n):

- Accepts a volume of size $W_1 \times H_1 \times D_1$.
- Requires four hyperparameters: number of filters $K$, their spatial extent $F$, the stride $S$, the amount of zero padding $P$.
- Produces a volume of size $W_2 \times H_2 \times D_2$ where $W_2 = (W_1 - F + 2P)/S + 1$, $H_2 = (H_1 - F + 2P)/S + 1$, $D_2 = K$.
- With parameter sharing, it introduces $F \cdot F \cdot D_1$ weights per filter, for a total of $(F \cdot F \cdot D_1) \cdot K$ weights and $K$ biases.
- **Common settings:** $K$ = powers of 2 (32, 64, 128, 512); $F = 3, S = 1, P = 1$; $F = 5, S = 1, P = 2$; $F = 5, S = 2$, $P$ = whatever fits; $F = 1, S = 1, P = 0$.

### Pooling Layer

- **Temel görev:**
  - **Downsampling:** temsilin uzaysal boyutunu küçültür → hesaplama maliyeti düşer, veri yönetilebilir olur.
  - **Özellikleri koruma:** küçük bölgelerdeki önemli özellikleri kaybetmeden daha küçük bir çıktı üretir.
- **Nasıl çalışır?** Her activation map üzerinde **bağımsız** çalışır; küçük pencereler kaydırılarak bir değer hesaplanır:
  - **Max pooling:** penceredeki en büyük değer.
  - **Average pooling:** penceredeki değerlerin ortalaması.
- **Örnek:** $224 \times 224 \times 64$ → pooling ile genişlik ve yükseklik yarıya düşer → $112 \times 112 \times 64$. Kanal sayısı (64) değişmez, çünkü pooling her harita üzerinde ayrı çalışır. Özelliklerin (edges, textures) genel yapısı korunurken gereksiz detaylar azalır.
- Pooling katmanının **öğrenilen parametresi yoktur**.

![Max pool, 2x2 filtre ve stride 2](fig/image192.png)

- $4 \times 4$ girişte her $2 \times 2$ blokta en büyük değer: $\max(1,1,5,6) = 6$, $\max(2,4,7,8) = 8$, $\max(3,2,1,2) = 3$, $\max(1,0,3,4) = 4$ → $\begin{bmatrix} 6 & 8 \\ 3 & 4 \end{bmatrix}$.

**PyTorch'ta küçük bir CNN** (32x32x3 giriş, 6 adet 5x5 filtre, pooling, 16 adet 5x5 filtre, FC 120–84–10 — LeNet-5 benzeri):

```python
import torch.nn as nn
import torch.nn.functional as F


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(3, 6, 5)
        self.pool = nn.MaxPool2d(2, 2)
        self.conv2 = nn.Conv2d(6, 16, 5)
        self.fc1 = nn.Linear(16 * 5 * 5, 120)
        self.fc2 = nn.Linear(120, 84)
        self.fc3 = nn.Linear(84, 10)

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        x = torch.flatten(x, 1) # flatten all dimensions except batch
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return x


net = Net()
```

```python
import torch.optim as optim

criterion = nn.CrossEntropyLoss()
optimizer = optim.SGD(net.parameters(), lr=0.001, momentum=0.9)

for epoch in range(2):  # loop over the dataset multiple times

    running_loss = 0.0
    for i, data in enumerate(trainloader, 0):
        # get the inputs; data is a list of [inputs, labels]
        inputs, labels = data

        # zero the parameter gradients
        optimizer.zero_grad()

        # forward + backward + optimize
        outputs = net(inputs)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        # print statistics
        running_loss += loss.item()
        if i % 2000 == 1999:    # print every 2000 mini-batches
            print(f'[{epoch + 1}, {i + 1:5d}] loss: {running_loss / 2000:.3f}')
            running_loss = 0.0

print('Finished Training')
```

> Kaynak: [Training a Classifier (CIFAR-10)](https://docs.pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html) — PyTorch Tutorials 2.15 (iki hücre birleştirildi). Boyutlar notla birebir: $32 \to 28$ (conv1) $\to 14$ (pool) $\to 10$ (conv2) $\to 5$ (pool), bu yüzden `fc1` girişi $16 \times 5 \times 5$.

### CNN Mimarileri

**LeNet-5** (LeCun et al., 1998) — el yazısı rakam tanıma (MNIST) için; modern CNN'lerin temelini oluşturan erken bir mimari:

| Katman | İşlem | Çıktı |
|---|---|---|
| Input | — | $32 \times 32$ |
| C1 | Conv $5 \times 5$, 6 filtre, stride 1 | $28 \times 28 \times 6$ |
| S2 | Subsampling (pooling) $2 \times 2$, stride 2 | $14 \times 14 \times 6$ |
| C3 | Conv $5 \times 5$, 16 filtre, stride 1 | $10 \times 10 \times 16$ |
| S4 | Subsampling $2 \times 2$, stride 2 | $5 \times 5 \times 16$ |
| C5 | Fully connected | 120 nöron |
| F6 | Fully connected | 84 nöron |
| Output | — | 10 nöron |

- Yapı: **[CONV – POOL – CONV – POOL – FC – FC]**. CONV yerel özellikleri öğrenir, POOL uzaysal boyutu ve maliyeti azaltır, FC özellikleri birleştirip sınıflandırır.

![LeNet-5 mimarisi: 32x32 giriş, C1–S2–C3–S4 convolution/subsampling katmanları, C5, F6 ve 10 çıkış.](fig/paper_lecun1998_fig2.png)

> Figür: LeCun, Bottou, Bengio & Haffner (1998), *Gradient-Based Learning Applied to Document Recognition*, Proc. IEEE, Figure 2 — [yazarın sitesindeki PDF](http://yann.lecun.com/exdb/publis/pdf/lecun-01a.pdf)

Figür yukarıdaki tablonun orijinali: her düzlem bir feature map (aynı ağırlıkları paylaşan birimler). C1'de 6 adet $28 \times 28$, S2'de 6 adet $14 \times 14$, C3'te 16 adet $10 \times 10$, S4'te 16 adet $5 \times 5$ map var; sonra 120–84–10 birimlik katmanlar. Paper'da son katman "Gaussian connections" (RBF birimleri) kullanır; bugünkü uygulamalarda yerine softmax'lı bir FC katman konur.

**AlexNet** (Krizhevsky, Sutskever & Hinton, 2012):

- **Girdi:** $227 \times 227 \times 3$ RGB görüntü.
- **CONV1:** 96 filtre, $11 \times 11$, stride 4 → $\frac{227 - 11}{4} + 1 = 55$ → $55 \times 55 \times 96$.
  - Parametre: filtre başına $11 \times 11 \times 3 + 1 = 364$; toplam $364 \times 96 = 34{,}944 \approx 35\text{K}$.
  - Büyük filtre ($11 \times 11$) ve geniş stride (4) ile hesaplamayı azaltır, uzaysal çözünürlüğü hızla düşürür; temel özellikleri (kenar, renk) öğrenir.
- **POOL1:** max pooling $3 \times 3$, stride 2 → $\frac{55 - 3}{2} + 1 = 27$ → $27 \times 27 \times 96$; **parametre: 0**. Amaç: uzaysal boyutu küçültmek, önemli özellikleri korumak; hesaplama maliyetini azaltır.
- **Tam (basitleştirilmiş) mimari:**

| # | Katman | Çıktı | Açıklama |
|---|---|---|---|
| 1 | INPUT | $227 \times 227 \times 3$ | |
| 2 | CONV1 | $55 \times 55 \times 96$ | 96 adet $11 \times 11$, stride 4, pad 0 |
| 3 | MAX POOL1 | $27 \times 27 \times 96$ | $3 \times 3$, stride 2 |
| 4 | NORM1 | $27 \times 27 \times 96$ | Normalizasyon katmanı |
| 5 | CONV2 | $27 \times 27 \times 256$ | 256 adet $5 \times 5$, stride 1, pad 2 |
| 6 | MAX POOL2 | $13 \times 13 \times 256$ | $3 \times 3$, stride 2 |
| 7 | NORM2 | $13 \times 13 \times 256$ | Normalizasyon katmanı |
| 8 | CONV3 | $13 \times 13 \times 384$ | 384 adet $3 \times 3$, stride 1, pad 1 |
| 9 | CONV4 | $13 \times 13 \times 384$ | 384 adet $3 \times 3$, stride 1, pad 1 |
| 10 | CONV5 | $13 \times 13 \times 256$ | 256 adet $3 \times 3$, stride 1, pad 1 |
| 11 | MAX POOL3 | $6 \times 6 \times 256$ | $3 \times 3$, stride 2 |
| 12 | FC6, FC7, FC8 | 4096, 4096, 1000 | FC8 = sınıf skorları |

- **Detaylar / retrospektif:** ReLU'yu büyük bir CNN'de başarıyla kullanan ilk önemli çalışma; normalizasyon (LRN) katmanları (artık yaygın değil); yoğun data augmentation; dropout 0.5; batch size 128; SGD momentum 0.9; learning rate $10^{-2}$, validation accuracy plato yapınca manuel olarak 10'a bölünmüş; L2 weight decay $5 \times 10^{-4}$; **7 CNN ensemble**: top-5 **hata** oranı %18.2 → %15.4.
- Ağın **60 milyon** parametresi ve **650.000** nöronu vardır.

![AlexNet mimarisi: iki GPU'ya bölünmüş 5 conv ve 3 FC katmanı.](fig/paper_krizhevsky2012_fig2.png)

> Figür: Krizhevsky, Sutskever & Hinton (2012), *ImageNet Classification with Deep Convolutional Neural Networks*, Figure 2 — [NeurIPS açık PDF](https://proceedings.neurips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf)

Figürde üst ve alt yarı iki ayrı GPU: CONV1'in 96 filtresi 48 + 48, CONV2'nin 256'sı 128 + 128 diye bölünmüş; GPU'lar sadece bazı katmanlarda (CONV3 ve FC'ler) haberleşiyor. Sonda 2048 + 2048 = 4096'lık iki FC ve 1000 sınıflık çıkış var. Figürün üst kenarı orijinal paper'da da kesik basılmıştır. Paper girişi $224 \times 224 \times 3$ yazar; $(227 - 11)/4 + 1 = 55$ aritmetiği tuttuğu için derslerde (CS231n dahil) $227$ kullanılır.

**Görselleştirme — katmanlar ne öğreniyor:**

- **Layer 1:** temel kenarlar, çizgiler, basit geometrik yapılar; renkli bloklar filtrelerin renk ve yönlere duyarlılığını gösterir.
- **Layer 2:** düşük seviyeli özellikler birleşir → eğriler, desenler; top image patches bu yapıların tetiklendiği bölgeleri gösterir.
- **Layer 3:** belirgin nesne parçaları (kapılar, yüzler, yazılar).
- **Layer 4:** nesne parçaları daha net (köpek yüzleri, oyuncaklar, bitkiler gibi spesifik gruplar).
- **Layer 5:** tüm nesneler ve kompleks detaylar (köpekler, araçlar, yüzler).

**VGGNet** (Simonyan & Zisserman, 2014):

- Sadece **$3 \times 3$ CONV** (stride 1, pad 1) ve **$2 \times 2$ MAX POOL** (stride 2).
- Konfigürasyonlar: A (11 ağırlık katmanı), A-LRN (11 + LRN), B (13), C (16), **D (16 — VGG-16)**, E (19 — VGG-19).
- **VGG-16 (D):** giriş $224 \times 224$ RGB; 2 adet conv3-64, 2 adet conv3-128, 3 adet conv3-256, 3 adet conv3-512, 3 adet daha conv3-512; her bloğun sonunda max pooling; ardından FC-4096, FC-4096, FC-1000, softmax.
- **Başarı:** top-5 hata — ILSVRC 2013 kazananı %11.2 → VGGNet (2014) %7.3.
- **Özellikler:** küçük filtrelerle ($3 \times 3$) derin yapı (iki $3 \times 3$ = bir $5 \times 5$'in receptive field'ı, daha az parametre ve daha çok non-linearity); parametre sayısı 133M–144M; D ve E en iyi sonuç veren konfigürasyonlardır. Küçük filtreler daha derin modele ve daha yüksek doğruluğa olanak sağlar.

**GoogLeNet** (Szegedy et al., 2014):

- **Inception modülü** tabanlı; ILSVRC 2014'te **%6.7 top-5 hata** ile birinci.
- **Inception modülü:** aynı anda farklı filtre boyutları ($1 \times 1$, $3 \times 3$, $5 \times 5$) ve $3 \times 3$ max pooling kullanarak özellik çıkarımını zenginleştirir; çıktıları **filter concatenation** ile birleştirir.
  - $1 \times 1$ conv: boyut azaltma, maliyet düşürme; $3 \times 3$: orta boyutlu filtreler; $5 \times 5$: geniş receptive field; max pooling: yerel en belirgin özellikler.
- Çok derin ama verimli: $1 \times 1$ konvolüsyonlarla maliyet azaltılır, paralel dallar performansı artırır. Modüler yapı daha derin ağlara olanak tanır.

**ResNet** (He et al., 2015):

- ILSVRC 2015'i **%3.57 top-5 hata** ile kazandı; MSRA ekibi beş ana alanda birinci oldu: ImageNet Classification (152 katmanlı "ultra-deep" ağ), ImageNet Detection (%16 daha iyi), ImageNet Localization (%27 daha iyi), COCO Detection (%11 daha iyi), COCO Segmentation (%12 daha iyi). Bu sonuçlar derinliğin önemini kanıtladı.
- **Derinlik devrimi:** AlexNet (2012) 8 katman → VGG (2014) 19 katman → ResNet (2015) **152 katman**. Buna rağmen ResNet-152 VGG'den daha az FLOP gerektirir (daha hızlı); eğitim 8 GPU'da 2–3 hafta.
- **Residual bloklar:** 34 katmanlı "plain" ağ ile residual ağ karşılaştırılır. Residual ağda birkaç katmanda bir **skip connection** eklenir; blok $F(\mathbf{x})$ yerine $F(\mathbf{x}) + \mathbf{x}$ çıkarır ("residual öğrenme"). Gradyan kısayoldan doğrudan akar → çok derin ağlar eğitilebilir hâle gelir (degradation / vanishing gradient problemi hafifler).

![Residual learning yapı taşı: iki weight layer F(x)'i öğrenir, identity shortcut x'i doğrudan ekler, çıkış F(x) + x.](fig/paper_he2016_fig2.png)

> Figür: He, Zhang, Ren & Sun (2016), *Deep Residual Learning for Image Recognition*, CVPR, Figure 2 — [arXiv:1512.03385](https://arxiv.org/abs/1512.03385)

Figürde sağdaki kavisli ok identity shortcut: ekstra parametresi yok, $\mathbf{x}$ olduğu gibi toplanıyor. Bloğun öğrenmesi gereken şey sadece "farkı" yani residual $F(\mathbf{x}) = H(\mathbf{x}) - \mathbf{x}$. Optimal dönüşüm identity'ye yakınsa ağırlıkları sıfıra itmek yeterli; bu, düz (plain) bir ağa identity öğretmekten çok daha kolay.
- Giriş $224 \times 224 \times 3$ → ilk conv + pooling sonrası $56 \times 56$.

### Ön İşleme ve Data Augmentation (AlexNet)

**Ön işleme:** "Dikdörtgen bir görüntü verildiğinde, önce kısa kenarı 256 olacak şekilde yeniden ölçeklendirdik ve ortaya çıkan görüntünün merkezinden $256 \times 256$ bir parça kırptık."

- **Yeniden ölçekleme:** kısa kenar 256 piksel, ortadan $256 \times 256$ kırpma.
- **Ortalama RGB'yi çıkarma (0-mean):** her görüntüden **ortalama giriş görüntüsü (mean image)** çıkarılır → piksel değerleri sıfır merkezli olur; ağırlıklar daha dengeli ve hızlı öğrenir; genel parlaklık farkları ortadan kalkar.
- **Kısaca:** görüntüyü sabit formata ($256 \times 256$) getirip ortalamayı çıkararak modelin girdilere duyarlılığını azaltır, daha sağlam öğrenme sağlarız.

**Data augmentation:** 60M parametreli büyük bir modelde veri eksikliği nedeniyle overfitting riski yüksektir.

1. **Rastgele patch çıkarma:** $256 \times 256$ görüntülerden rastgele **$224 \times 224$** parçalar kesilir; model her adımda farklı varyasyon görür.
2. **Yatay yansımalar (horizontal flip):** görüntülerin yatay çevrilmiş kopyaları da kullanılır; model simetri değişimlerine karşı duyarsız olur.
3. Bu ikisi eğitim setini **2048 kat** büyütür ($32 \times 32$ konum $\times$ 2 yansıma); örnekler birbirine çok bağımlı olsa da genelleme artar.
4. **RGB yoğunluk değiştirme (PCA color augmentation):** ImageNet eğitim setindeki RGB piksel değerleri üzerinde **PCA** yapılır; her görüntüye, bulunan principal component'ların, ilgili eigenvalue'lar ile **ortalaması 0, standart sapması 0.1** olan Gaussian rastgele değişkenin çarpımı kadar katı eklenir. Bu, doğal görüntülerin önemli bir özelliğini yakalar: nesne kimliği aydınlatmanın yoğunluğu ve rengindeki değişimlere karşı **invariant**'tır. Top-1 hata oranını %1'in üzerinde azaltmıştır.

**Diğer yöntemler ("Get creative!"):** translation (kaydırma), rotation (döndürme), stretching (germe), shearing (eğme), lens distortions (mercek bozulmaları).

- **Neden kullanılır?** Veri çeşitliliği; döndürülmüş/kaydırılmış/bozulmuş görüntülere karşı dayanıklılık; modelin orijinal görüntüleri ezberlemesini (overfitting) önleme.

### Transfer Learning

Derin bir ağı sıfırdan eğitmek yerine, **farklı bir kaynak görev** üzerinde eğitilmiş bir ağı (ör. ImageNet: milyonlarca görüntü, 1000 sınıf) alıp kendi alanınıza ve hedef görevinize **uyarlayabilirsiniz**. Transfer learning, bir alanda edinilen bilginin başka bir alana aktarılmasını ifade eden genel terimdir.

- **Kaynak görev:** modelin eğitildiği orijinal görev (ör. ImageNet sınıflandırma).
- **Hedef görev:** uyarlanmak istenen yeni görev (ör. tıbbi görüntü sınıflandırma veya farklı nesne tespiti).
- **Neden kullanılır?** Daha az veri gerekir; zaman tasarrufu (sıfırdan eğitilmez); büyük veride öğrenilmiş genel özellikler sayesinde yüksek performans.
- **Adım adım:** (1) önceden eğitilmiş model seç (ResNet, VGG, Inception); (2) son katmanları hedef sınıf sayısına göre değiştir; ilk katmanları dondur veya tüm ağı **fine-tune** et; (3) yeni veriyle kısa bir eğitim yap.

![Transfer: conv katmanları korunur, üstte shallow classifier (ör. SVM)](fig/image225.png)

- **Feature detection:** önceden eğitilmiş ağın **feature extractor** kısmı (conv1–conv3) kullanılır; fully connected katmanlar (fc1, fc2, softmax) kesilir; çıkan özellikler hedef veri üzerinde basit bir sınıflandırıcıyla (ör. SVM — Week 7) sınıflandırılır.

![Veri miktarına göre: feature extractor vs fine-tuning](fig/image227.png)

| Durum | Ne yapılır |
|---|---|
| 1. ImageNet üzerinde eğit | Ağ genel özellikleri (kenar, doku, basit yapılar) öğrenir |
| 2. Küçük veri seti: **feature extractor** | Conv katmanları dondurulur; sadece üstteki FC/softmax eğitilir → overfitting riski azalır |
| 3. Orta veri seti: **fine-tuning** | Daha çok veri = ağın daha büyük kısmı (veya tamamı) yeniden eğitilir; alt katmanlar korunabilir |

- **İpucu:** fine-tuning'de en üst katmanda orijinal learning rate'in ~**1/10**'u, ara katmanlarda ~**1/100**'ü kullanılır — önceden öğrenilenler bozulmadan yeni veriye uyum sağlanır.
- **Önemli noktalar:** *dondurmak* = önceden öğrenilmiş ağırlıkların güncellenmesini engellemek; *fine-tune* = ağı küçük learning rate ile yeniden eğitmek; *özellik çıkarma* = alt katmanlar dondurulup sadece son katmanlar eğitilir.

```python
model_ft = models.resnet18(weights='IMAGENET1K_V1')
num_ftrs = model_ft.fc.in_features
## Here the size of each output sample is set to 2.
## Alternatively, it can be generalized to ``nn.Linear(num_ftrs, len(class_names))``.
model_ft.fc = nn.Linear(num_ftrs, 2)

model_ft = model_ft.to(device)

criterion = nn.CrossEntropyLoss()

## Observe that all parameters are being optimized
optimizer_ft = optim.SGD(model_ft.parameters(), lr=0.001, momentum=0.9)
```

> Kaynak: [Transfer Learning for Computer Vision Tutorial — Finetuning the ConvNet](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html#finetuning-the-convnet) — PyTorch Tutorials 2.15 (scheduler satırı çıkarıldı; uyarlanmıştır)

```python
model_conv = torchvision.models.resnet18(weights='IMAGENET1K_V1')
for param in model_conv.parameters():
    param.requires_grad = False

## Parameters of newly constructed modules have requires_grad=True by default
num_ftrs = model_conv.fc.in_features
model_conv.fc = nn.Linear(num_ftrs, 2)

model_conv = model_conv.to(device)

criterion = nn.CrossEntropyLoss()

## Observe that only parameters of final layer are being optimized as
## opposed to before.
optimizer_conv = optim.SGD(model_conv.fc.parameters(), lr=0.001, momentum=0.9)
```

> Kaynak: [Transfer Learning for Computer Vision Tutorial — ConvNet as fixed feature extractor](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html#convnet-as-fixed-feature-extractor) — PyTorch Tutorials 2.15 (scheduler satırı çıkarıldı; uyarlanmıştır)

### Transformers for Images

**Pikseller üzerinde self-attention:**

1. Görüntü piksellere ayrılır ve düzleştirilir (piksel dizisi).
2. **(a) Autoregressive model:** pikselleri sırayla (soldan sağa, yukarıdan aşağı) işler; her piksel **kendinden önceki** piksellere bağlıdır; hedef sıradaki pikseli tahmin etmek. Tek yönlü bağlam sınırlıdır ve eğitim daha uzun sürebilir.
3. **(b) BERT benzeri model:** tüm pikseller arasında **eş zamanlı** self-attention; maskelenmiş pikseller diğer tüm piksellerle ilişkilendirilerek tahmin edilir. Daha geniş bağlam, ama tüm piksel çiftleri hesaba katıldığı için maliyet yüksek ($O(n^2)$).

**Vision Transformer (ViT)** (Dosovitskiy et al., 2020):

![ViT: patch'ler + position embedding + [class] token → Transformer](fig/image231.png)

1. **Görüntü parçalama:** görüntü $16 \times 16$ piksellik **patch**'lere bölünür; her biri $16 \times 16 \times 3 = 768$ boyutlu bir vektördür.
2. **Lineer projeksiyon:** patch'ler $D$ boyutlu vektörlere projekte edilir.
3. **Position embedding:** her pozisyon için öğrenilmiş $D$ boyutlu konum vektörü eklenir (sıralama bilgisi).
4. **Classification token:** ekstra, öğrenilen bir $D$ boyutlu token (NLP'deki [CLS] gibi) tüm patch'leri özetler.
5. **Transformer bloğu:** NLP Transformer'ı ile aynı yapı; patch'ler arası ilişkileri öğrenir.
6. **Lineer çıktı:** [CLS] çıktısı lineer projeksiyonla $C$ boyutlu sınıf skorlarına dönüştürülür.

![ViT vs ResNet (BiT): ön eğitim veri seti büyüdükçe ImageNet top-1](fig/image232.png)

- **Eksenler:** Y = ImageNet top-1 doğruluğu (%), X = ön eğitim veri seti: ImageNet (küçük), ImageNet-21k (daha büyük), JFT-300M (300 milyon görüntü).
- **Karşılaştırma:** gri bant **BiT** (Big Transfer, ResNet tabanlı) modellerinin aralığı; renkli noktalar ViT-B/32, ViT-B/16, ViT-L/32, ViT-L/16, ViT-H/14 (en büyük turuncu nokta).
- Sadece ImageNet ile ön eğitimde büyük ViT'ler ResNet'lerin **gerisinde** kalır (CNN'lerin inductive bias'ı — locality, translation equivariance — küçük veride avantajlı). Veri büyüdükçe ViT'ler yetişir ve JFT-300M'de ViT-H/14 en iyi sonucu verir.
- **Sonuç:** Vision Transformer'lar çok büyük veri setleriyle ön eğitildiğinde ResNet'lere eşit veya biraz daha yüksek doğruluk elde ediyor ve ölçeklendikçe doğruluk artıyor.

### CLIP — Dil-Görüntü Contrastive Ön Eğitimi

"Tamam, metinleri Transformer'larla kodlayabiliyoruz, görüntüleri de Transformer'larla kodlayabiliyoruz... Mimariler artık temelde aynı olduğuna göre, her iki modalitede tek bir modeli eğitebilir miyiz?"

- **OpenAI CLIP** (Radford et al., 2021): web'den **400 milyon (görüntü, metin)** çifti toplanır.
- Basit bir **contrastive loss** ile bir **image encoder** ve bir **text encoder** eğitilir: bir görüntü ve metin koleksiyonu verildiğinde, hangi (görüntü, metin) çiftlerinin gerçekten veri setinde birlikte yer aldığını tahmin et.

![1. Contrastive pre-training: N×N benzerlik matrisi](fig/image233.png)

1. **Contrastive pre-training:** "pepper the aussie pup" → text encoder → $T_1, T_2, \dots, T_N$; görüntüler → image encoder → $I_1, I_2, \dots, I_N$. $N \times N$ matriste her çiftin benzerliği $I_i \cdot T_j$ hesaplanır; köşegen (doğru çiftler) yüksek, diğerleri düşük olacak şekilde eğitilir.

![2–3. Etiket metninden sınıflandırıcı ve zero-shot tahmin](fig/image234.png)

2. **Etiket metninden sınıflandırıcı oluştur** ("Similar to GPT-3, you can use CLIP for zero-shot learning"): plane, car, dog, bird → "a photo of a {object}." → text encoder → $T_1, \dots, T_N$.
3. **Zero-shot tahmin:** bir görüntü (ör. köpek) → image encoder → $I_1$; $I_1$ tüm $T_j$'lerle karşılaştırılır; en yüksek eşleşme: **"a photo of a dog."** — bu sınıflar için hiç etiketli eğitim yapılmadan.

### Dimensionality Reduction Yöntemleri

- **Matrix Factorization:** büyük bir matrisi daha küçük matrislerin çarpımına ayırarak veriyi özetler.
- **Principal Component Analysis (PCA):** veriyi en fazla varyansı açıklayan eksenlere projekte ederek boyutunu azaltır.
- **Non-negative Matrix Factorization (NMF):** yalnızca negatif olmayan değerlerle veriyi iki küçük matrisin çarpımı olarak temsil eder.
- **Latent Dirichlet Allocation (LDA):** metin verisinde dokümanları gizli konulara (topic) ayrıştırır.
- **Manifold Learning:** verinin yattığı düşük boyutlu (non-linear) yapıyı öğrenerek boyut indirger.
- **Multidimensional Scaling (MDS):** noktalar arası mesafeleri koruyarak veriyi düşük boyutlu uzaya taşır.
- **t-SNE:** benzer noktaları yakın tutarak veriyi (genelde 2D/3D) görselleştirir; özellikle yüksek boyutlu veride etkilidir.

### Sık yapılan hatalar / sınav tuzakları

- Tek perceptron XOR'u **çözemez** (lineer ayrılamaz); en az bir gizli katman gerekir.
- Perceptron convergence theorem sadece **lineer ayrılabilir** veride garanti verir.
- Gradient descent'te güncelleme **negatif** gradyan yönündedir: $\theta \leftarrow \theta - \eta\nabla E$.
- Backprop'ta $\delta^{(l)} = (\Theta^{(l)})^T\delta^{(l+1)} \odot g'(\mathbf{z}^{(l)})$ — $g'$ çarpanını unutma; log loss'un başında **eksi** işareti var.
- Sigmoid türevi en fazla 0.25 → derin ağlarda vanishing gradient; ReLU'da ise dead ReLU.
- Conv çıktı boyutu: $(N - F + 2P)/S + 1$; filtre derinliği **her zaman** giriş derinliğine eşittir; parametre sayısı $(F \cdot F \cdot D_{\text{in}} + 1) \cdot K$ — bias'ı unutma.
- Pooling'in parametresi yoktur ve kanal sayısını değiştirmez.
- PyTorch `CrossEntropyLoss` softmax'ı kendisi uygular: modele ayrıca softmax koyma.
- "Top-5 error" ile "accuracy"'yi karıştırma (AlexNet ensemble'ı **hatayı** %18.2'den %15.4'e düşürdü).

### Endüstride

- **PyTorch** (`torch.nn`, autograd, `torchvision.models` önceden eğitilmiş ağırlıklar), TensorFlow/Keras, JAX; tablo verisinde küçük MLP için `sklearn.neural_network.MLPClassifier`.
- Görüntüde pratik: önceden eğitilmiş ResNet/EfficientNet/ViT + fine-tuning; Hugging Face `transformers` ve `timm` model hub'ları; augmentation için `torchvision.transforms` / Albumentations.
- CLIP tarzı embedding'ler: zero-shot sınıflandırma, görüntü–metin arama, vektör veritabanlarıyla (Week 4) semantic image search.

### Kaynaklar

- Rumelhart, D. E., Hinton, G. E., Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323, 533–536. [DOI 10.1038/323533a0](https://doi.org/10.1038/323533a0)
- Rosenblatt, F. (1958). The perceptron: A probabilistic model for information storage and organization in the brain. *Psychological Review*, 65(6). [DOI 10.1037/h0042519](https://doi.org/10.1037/h0042519)
- Minsky, M., Papert, S. (1969). *Perceptrons*. MIT Press. (Kitap; açık erişim yok.)
- Mitchell, T. M. (1997). *Machine Learning* — Bölüm 4 (Artificial Neural Networks: perceptron, gradient descent, backpropagation). [Kitap sayfası](https://www.cs.cmu.edu/~tom/mlbook.html)
- Bishop, C. M. (2006). *Pattern Recognition and Machine Learning* — Bölüm 5 (Neural Networks, error backpropagation). [Açık erişim PDF sayfası](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)
- Goodfellow, I., Bengio, Y., Courville, A. (2016). *Deep Learning* — Bölüm 6 (deep feedforward networks), Bölüm 9 (convolutional networks). [Açık erişim](https://www.deeplearningbook.org/)
- Hubel, D. H., Wiesel, T. N. (1962). Receptive fields, binocular interaction and functional architecture in the cat's visual cortex. *J. Physiology*, 160(1). [DOI 10.1113/jphysiol.1962.sp006837](https://doi.org/10.1113/jphysiol.1962.sp006837)
- LeCun, Y., Bottou, L., Bengio, Y., Haffner, P. (1998). Gradient-based learning applied to document recognition. *Proc. IEEE*, 86(11). [DOI 10.1109/5.726791](https://doi.org/10.1109/5.726791)
- Nair, V., Hinton, G. E. (2010). Rectified Linear Units Improve Restricted Boltzmann Machines. *ICML*. [PDF](https://www.cs.toronto.edu/~hinton/absps/reluICML.pdf)
- Krizhevsky, A., Sutskever, I., Hinton, G. E. (2012). ImageNet Classification with Deep Convolutional Neural Networks. *NeurIPS*. [Bildiri sayfası](https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html)
- Simonyan, K., Zisserman, A. (2014). Very Deep Convolutional Networks for Large-Scale Image Recognition. [arXiv:1409.1556](https://arxiv.org/abs/1409.1556)
- Szegedy, C. et al. (2014). Going Deeper with Convolutions. [arXiv:1409.4842](https://arxiv.org/abs/1409.4842)
- He, K., Zhang, X., Ren, S., Sun, J. (2015). Deep Residual Learning for Image Recognition. *CVPR 2016*. [arXiv:1512.03385](https://arxiv.org/abs/1512.03385)
- Dumoulin, V., Visin, F. (2016). A guide to convolution arithmetic for deep learning. [arXiv:1603.07285](https://arxiv.org/abs/1603.07285)
- Dosovitskiy, A. et al. (2020). An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale. [arXiv:2010.11929](https://arxiv.org/abs/2010.11929)
- Radford, A. et al. (2021). Learning Transferable Visual Models From Natural Language Supervision (CLIP). [arXiv:2103.00020](https://arxiv.org/abs/2103.00020)
- Stanford CS231n ders notları: [Convolutional Neural Networks](https://cs231n.github.io/convolutional-networks/)
- PyTorch Tutorials: [Build the Neural Network](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html), [Autograd](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html), [Training a Classifier](https://docs.pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html), [Transfer Learning](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html); scikit-learn: [Neural network models (supervised)](https://scikit-learn.org/stable/modules/neural_networks_supervised.html)

## Ek A — Düzeltme günlüğü (orijinal notlarda düzeltilenler)

- [Week 1 / Curse of Dimensionality] Notta: "the distance between points grows exponentially" → Doğrusu: "uzayın hacmi (ve gereken veri miktarı) boyutla üstel büyür; noktalar seyrekleşir ve mesafeler birbirine benzeşir" (ESL §2.5)
- [Week 1 / Popular methods] Notta: "Random Forests and XGBoost ... reduce variance" → Doğrusu: "Random Forest (bagging) esas olarak variance'ı, boosting (XGBoost) esas olarak bias'ı azaltır" (ESL Bölüm 10, 15)
- [Week 1 / Cosine] Notta: "ratheAr" → "rather" (yazım)
- [Week 1 / SAX] Notta: "if the curve is going upwards, the symbol 'c' ... going down 'a'" → Doğrusu: "sembol, PAA segment ortalamasının hangi breakpoint aralığına düştüğüne göre atanır (yüksek → c, düşük → a); eğimle ilgili değil" (Lin et al., 2003)
- [Week 1 / SAX binarization] Figürde "cbaabcb" altında "1000011" yazıyor; son "b" için 1 kodlaması yazılan kuralla (c→1, a/b→0) tutarlı değil — emin olunamadı, figür olduğu gibi bırakıldı.
- [Week 2 / Density] Notta: "Lmax = N(N−1)/2" (koşulsuz) → Doğrusu: "undirected için N(N−1)/2, directed için N(N−1)" (Barabási, Network Science, Bölüm 2)
- [Week 2 / Transformers] Notta: "Transformers (BERT, ELMo, GPT-3, T5) ... look both forward and backward" → Doğrusu: "ELMo Transformer değil, bidirectional LSTM; GPT soldan sağa (unidirectional); BERT bidirectional" (Peters et al. 2018; Devlin et al. 2019)
- [Week 2 / Isolates] Notta: "F and G become isolates" → Doğrusu: "isolate kesin tanımıyla degree'si 0 olan node'dur; F–G küçük bir connected component'tir" (NetworkX `isolates` tanımı)
- [Week 2 / Katz] Notta: "gives more weight to immediate neighbors and direct connections" → netleştirildi: "tüm walk'ları α^k ile azaltarak sayar ve her node'a β baseline verir"
- [Week 2 / Precision] Notta: "Precision (Specificity)" → Doğrusu: "Precision = positive predictive value = TP/(TP+FP); specificity = TN/(TN+FP)"
- [Week 2 / Misclassification] Figürde: "(1/n) Σ_{i=0}^{N}" → Doğrusu: "(1/n) Σ_{i=1}^{n}"
- [Week 2 / F1] Notta: "F1 is not symmetric, may weigh precision and recall differently" → Doğrusu: "F1 precision ve recall'a göre simetriktir (eşit ağırlık); simetrik olmadığı şey sınıf seçimidir — hangi sınıfın pozitif olduğuna bağlı, TN'yi yok sayar"
- [Week 2 / ROC threshold figürü] Figürde: "TPR = 3/10 = 0.5" → Doğrusu: "3/10 = 0.3"
- [Week 2 / AUC] Notta: "AUC=76% means the model correctly distinguishes ... 76% of the time" → netleştirildi: "rastgele bir pozitifin skoru rastgele bir negatifinkinden %76 olasılıkla yüksektir" (Fawcett 2006)
- [Week 2 / Stratified K-Fold] Notta: "negatifleri ayrı pozitifleri ayrı bölmek, k'i training olarak sabit tutup diğer k−1'i sırasıyla val fold olarak kullanmak (computationally big)" → Doğrusu: "her fold sınıf oranını korur; prosedür ve maliyet normal K-fold ile aynı (K eğitim)" (scikit-learn StratifiedKFold)
- [Week 2 / LASSO cons] Notta: "Computationally intensive, especially for large datasets" → yumuşatıldı: L1-logistic genelde ucuzdur; asıl maliyet λ'nın CV ile ayarlanması
- [Week 3 / Huffman] Notta: "Characters A and B: 00 and 01 (2 bits each), Character C: 10 (2 bits)" → Doğrusu: "A = 000, B = 001 (3 bit), C = 01 (2 bit), D = 1 (1 bit)" — notun kendi E[X] hesabı (3·0.125+3·0.125+2·0.25+1·0.5 = 1.75) ve Huffman ağacı figürü bunu gösteriyor
- [Week 3 / Best attribute] Notta: "we should choose Humidity as the first attribute" → Doğrusu: "Humidity vs Wind karşılaştırmasında Humidity daha iyi; ancak tüm attribute'lar arasında Gain(Outlook)=0.246 en yüksek olduğundan root Outlook'tur" (Mitchell 1997, §3.4.2)
- [Week 3 / Regression tree] El yazısı notta: "x̄1: avg for left, x̄2: avg for right" → Doğrusu: "ȳ1, ȳ2 — hedef değerlerin (y) ortalamaları"
- [Week 3 / Ensembles] Notta: "If a model underfits ... combine it with low-variance models (Boosting); if overfits ... combine it with low-bias models (Bagging)" → Doğrusu: "Underfit eden (high-bias) zayıf modeller boosting ile birleştirilir (bias azalır); overfit eden (high-variance, low-bias) modeller bagging ile birleştirilir (variance azalır)" (ESL Bölüm 10, 15)
- [Week 3 / Bagging] Notta: "Introduced by Leo Breiman in 1994" → netleştirildi: "1994 teknik rapor, 1996 Machine Learning dergisi" (Breiman 1996)
- [Week 3 / Averaging] Eklendi: Var(X̄)=Var(X)/N sadece bağımsız modeller için; korelasyonlu durumda ρσ² + (1−ρ)σ²/N (ESL §15.2)
- [Week 4 / Error rates] Notta: "Training Error generally decreases as the value of K increases" → Doğrusu: "training error K=1'de 0'dır ve K arttıkça artar" (figür image73 ve ESL §2.3)
- [Week 4 / Optimal K] Notta: "optimal K value lies where the training error is low and the test error is minimized" → Doğrusu: "optimal K validation/test error'ın minimum olduğu yerdir; training error orada düşük değildir"
- [Week 4 / Metric] Notta: "d(x,y) > 0 (non-negativity)" → Doğrusu: "d(x,y) ≥ 0" (x = y iken 0 olabilmeli)
- [Week 4 / Normalizer] Notta: "normalizes data points to unit norm" → netleştirildi: "satır (örnek) bazında çalışır, feature bazında değil" (scikit-learn Normalizer)
- [Week 5 / Logistic Regression] Notta: "y = z / 1+z" → Doğrusu: "y = 1/(1+e^{-z}) (sigmoid)" (Bishop §4.3.2)
- [Week 5 / Multiple Linear Regression] Notta: "features x1,x2,…,wn" → Doğrusu: "x1, x2, …, xn" (yazım)
- [Week 5 / Polynomial Regression] Notta: "w_nx^ny" → Doğrusu: "w_M x^M" (yazım)
- [Week 5 / Regularization, too small λ] Notta: "When λ, the regularization term has no effect" → Doğrusu: "λ → 0 (ln λ = −∞) olduğunda" (Bishop Fig. 1.7)
- [Week 5 / Moderate λ] Notta: "(λ = −18)" → Doğrusu: "ln λ = −18" (λ negatif olamaz; Bishop Fig. 1.7)
- [Week 5 / Bias-variance tradeoff] Notta: "Minimum value of bias^2 + variance is around 0.31" → Doğrusu: "ln λ ≈ −0.31 civarında" (figür image89, Bishop Fig. 3.6)
- [Week 5 / Bias] Notta: "how far off the model's predictions are from the actual values on average" → netleştirildi: "tüm training set'ler üzerinden ortalama tahminin gerçek fonksiyondan uzaklığı" (Bishop §3.2)
- [Week 5 / Overfitting] Notta: "optimal MMM" → "optimal M (polinom derecesi)" (bozuk kopya)
- [Week 5 / R²] Notta: "R², 0 ile 1 arasında bir değere sahiptir" → netleştirildi: "intercept'li OLS'te training verisinde; test verisinde negatif olabilir" (scikit-learn r2_score)
- [Week 5 / Correlation] Notta: "r = 0 ... hiçbir doğrusal ilişki yok" doğru; netleştirildi: non-linear ilişki olabilir
- [Week 6 / Bayes Classifier] Notta: "P(Ci | X) = P(X | Ci) * P(Ci)" → Doğrusu: "P(Ci | X) = P(X | Ci) P(Ci) / P(X) (karşılaştırmada ∝)" (payda eksikti; Bishop §1.5)
- [Week 6 / Kanser testi figürü] Figürde: "NO (kanser yok) → Positive Test: True Positive" → Doğrusu: "False Positive" (hesap 0.397 doğru)
- [Week 6 / Bayes Error] Notta: "integral ... over all possible values of x for each class" → Doğrusu: "her sınıfın decision region'ı R_k üzerinden; toplam doğru sınıflama olasılığıdır" (Bishop §1.5.1)
- [Week 6 / Text NB] Notta: "Continuous features (Multinomial document model)" → Doğrusu: "count (frekans) features — kesikli sayımlar" (McCallum & Nigam 1998)
- [Week 6 / Bernoulli örneği] Notta: "P(Sport | X_new) = 3/6 * (1 - 1/6) * ... = 5.6 * 10^-3" → Doğrusu: "çarpıma prior 6/11 de girer ve sonuç normalize edilmemiş (∝) değerdir; prior olmadan 1.03e-2 çıkar" (kendi hesabım, image105 matrisinden)
- [Week 6 / PlayTennis] Notta: "Example from Mitchell Chp 3" → netleştirildi: "tablo Mitchell Table 3.2, Naive Bayes örneği §6.9.1"; posteriorlar 0.0053 / 0.0206 (Mitchell), notta yuvarlanmış prior ile 0.0052 / 0.0205
- [Week 6 / MAP] Notta: "Maximum A Posteriori (MAP) estimation" → netleştirildi: "MAP decision rule" (MAP estimation genelde parametre tahmini için kullanılır)
- [Week 7 / Support vectors] Notta: "b / ||w|| denotes the distance from the origin to the decision boundary" → Doğrusu: "|b| / ||w||" (mesafe negatif olamaz)
- [Week 7 / Support vectors] Notta: "Support vectors are the data points closest to the decision boundary" → netleştirildi: "soft margin'de α_i > 0 olan tüm noktalar (margin'i ihlal edenler dahil)" (Bishop §7.1.1)
- [Week 7 / Primal vs dual] Notta: "If N << d solving the dual form is more efficient" → Doğrusu: "N ≪ D (feature space boyutu) ise"; yarım kalan cümle tamamlandı: "primal w ∈ R^D, dual α ∈ R^N için çözülür"
- [Week 7 / Kernel trick] Notta: "Complexity of learning depends on N (usually O(N³))" → netleştirildi: "genel QP için en kötü O(N³); libsvm pratikte O(d·N²)–O(d·N³)" (scikit-learn SVM Complexity)
- [Week 7 / Noisy data] Notta: "Solution 1: Use very powerful kernels ... A solution with a larger margin is often preferable" → sıra düzeltildi: güçlü kernel = overfitting riski; daha geniş margin + ihlal = soft margin (ikinci çözüm). Üç kez kopyalanmış "trade-off" paragrafı teke indirildi
- [Week 7 / RBF C] Notta: "(as noted in your description)" → kaldırıldı (kopyalanmış sohbet artığı)
- [Week 8 / (NOT x1) AND (NOT x2)] Notta: "x₁ = 0, x₂ = 0 → (1 × -20) + (1 × -20) + 10 = -30 → 1" → Doğrusu: "ağırlıklar ham girişlerle çarpılır: (0)(-20) + (0)(-20) + 10 = 10 → 1" (−30 sonucu 0 verirdi)
- [Week 8 / XNOR tablosu, image151] Figürde (0,1) ve (1,0) için çıkış "-10-1*20-1*20 < 0" → Doğrusu: "-10 + 20·0 + 20·0 = -10 < 0" (gizli birimler 0 iken); sonuç (0) aynı
- [Week 8 / Perceptron yakınsama] Notta: "[Minicksy & Papert, 1969]" → Doğrusu: "yakınsama teoremi Rosenblatt (1962) / Novikoff (1962); Minsky & Papert (1969) tek katmanlı perceptron'un sınırlarını (XOR) gösterdi"
- [Week 8 / Forward pass örneği] Notta: "z_h = W^T x" → Doğrusu: "z_h = W x" (yapılan hesap Wx; W^T x = [1.9, 2.1] olurdu)
- [Week 8 / Forward pass örneği] Notta: "L = ½(2.34)² = 2.7356" → Doğrusu: "≈ 2.7378" (2.34² = 5.4756)
- [Week 8 / Backprop δ] Figürde: "δ2(2) = Θ12(2) δ1(3) + Θ22(2) δ2(3)" → Doğrusu (formal): "(Θ12 δ1 + Θ22 δ2) · g'(z2(2))" (Ng'nin sezgisel slaytı g' çarpanını atlar; Bishop §5.3.1)
- [Week 8 / Log loss] Figürde: "cost(x) = y log h(x) + (1−y) log(1−h(x))" → Doğrusu: "cost = −[y log h + (1−y) log(1−h)]" (eksi işareti eksikti)
- [Week 8 / Gradient descent] Notta: "gradient = Σ xi (yi − f(xi))" ve "w ← w + η·gradient" → netleştirildi: bu ifade negatif gradyan yönüdür; standart yazım θ ← θ − η ∂E/∂θ ile aynı
- [Week 8 / Conv örneği, image187] Notta: "28x28x3 giriş ... aktivasyon haritası 28x28x5 olacaktır" ve aynı sayfada 24x24 hesaplanıyor → Doğrusu: "28x28 giriş → 24x24x5; 28x28x5 çıktısı 32x32x3 girişten gelir" (O = (N−F+2P)/S + 1)
- [Week 8 / LeNet-5] Notta: "1998'de önerilen ilk CNN mimarilerinden biri" → netleştirildi: "LeNet-5 1998'de yayımlandı; daha önce Neocognitron (Fukushima, 1980) ve LeCun et al. (1989) CNN'leri vardı"
- [Week 8 / AlexNet parametre] Notta: "11x11x3 (filtre boyutu) + 1 (bias) = 363 parametre" ve "(11×11×3)×96 = 35,000" → Doğrusu: "11·11·3 + 1 = 364; 364 × 96 = 34,944 ≈ 35K" (Krizhevsky et al., 2012)
- [Week 8 / AlexNet ensemble] Notta: "7 CNN Ensemble: Doğruluk %18.2'den %15.4'e düşürülmüş" → Doğrusu: "top-5 hata oranı %18.2'den %15.4'e düştü" (Krizhevsky et al., 2012, Tablo 2)
- [Week 8 / AlexNet ReLU] Notta: "ReLU: İlk kullanımı" → netleştirildi: "ReLU'yu büyük CNN'de başarıyla kullanan ilk önemli çalışma; ReLU daha önce Nair & Hinton (2010)"
- [Week 8 / VGG-16] Notta: "İlk Katman: conv3-64" → Doğrusu: "2 adet conv3-64" (Simonyan & Zisserman 2014, Tablo 1, konfigürasyon D)
- [Week 8 / ViT vs ResNet] Notta: "Daha büyük veri setleriyle ViT modelleri ResNet'leri önemli ölçüde geride bırakıyor"; "BiT doğruluğu sabit kalıyor" → netleştirildi: "küçük veride ViT geride; JFT-300M'de eşit veya biraz üstün; BiT bandı da veriyle yükseliyor" (Dosovitskiy et al. 2020, Fig. 3)
- [Week 8 / Feed forward örneği] Notta: başıboş satır "= 2 × 8 + 1 × 9 = 16 + 9 = 25" → bağlamına yerleştirildi: a3 = 8, a4 = 9, a5 = 2·8 + 1·9 = 25 (g = identity varsayımıyla)
