---
course: ML
course_title: "Machine Learning (CS 412)"
title: "Week 6 — Bayesian Approaches"
language: tr
source: ML/06_week6_bayesian.md
covers:
  - "Bayes theorem: posterior, likelihood, prior, evidence; mahkeme ve kanser testi örnekleri"
  - "Bayesian decision (MAP kuralı), Bayes classifier ve Bayes error rate"
  - "Classification paradigms (discriminative vs generative) ve inference ile decision'ı neden ayırırız"
  - "Naive Bayes: conditional independence, türetme, PlayTennis örneği"
  - "Text classification: Bernoulli vs Multinomial document model, log-probability ve Laplace smoothing"
sections:
  - {line: 43, title: "Bayes Theorem"}
  - {line: 80, title: "Bayesian Decision"}
  - {line: 108, title: "Bayes Error"}
  - {line: 137, title: "Classification Paradigms"}
  - {line: 145, title: "Why Separate Inference and Decision"}
  - {line: 161, title: "Bayes Classifier"}
  - {line: 179, title: "Naive Bayes Classifier"}
  - {line: 201, title: "Independence"}
  - {line: 210, title: "Naive Bayes Classifier — Derivation"}
  - {line: 228, title: "Example from Mitchell — PlayTennis"}
  - {line: 271, title: "Naive Bayes with Textual Data (Text Classification)"}
  - {line: 310, title: "Classification with Bernoulli Model"}
  - {line: 342, title: "Classification with Multinomial Model"}
  - {line: 435, title: "Things to Know About Naive Bayes Implementations"}
  - {line: 466, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 475, title: "Endüstride"}
  - {line: 481, title: "Kaynaklar"}
---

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

![Mahkeme ve kanser testi olasılık ağaçları](../../../ML/fig/image97.png)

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

![Likelihoods, likelihood × prior ve posterior'lar; decision boundary](../../../ML/fig/image102.png)

- Üst: class conditional $p(x \mid C_1)$, $p(x \mid C_2)$. Orta: prior ile çarpılmış hâlleri — $P(C_1)$ büyük olduğu için decision boundary sağa kayar. Alt: posterior'lar; boundary $P(C_1 \mid x) = P(C_2 \mid x)$ olan noktadır.

![İki sınıfın joint olasılıkları p(x, C1), p(x, C2), karar sınırı x̂ ve hata bölgeleri (kırmızı, yeşil, mavi).](../../../ML/fig/book_prml_fig1_24.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 1.24 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figür, Bayes error formülündeki integrallerin alan olarak hâli. $\hat{x}$'in solu $\mathcal{R}_1$, sağı $\mathcal{R}_2$. Yeşil + kırmızı alan $\mathcal{R}_1$'e düşen $C_2$ noktaları, mavi alan $\mathcal{R}_2$'ye düşen $C_1$ noktaları, yani toplam hata. Sınırı kaydırınca yeşil + mavi sabit kalır, sadece kırmızı alan değişir. Sınır iki eğrinin kesiştiği $x_0$'a çekilince kırmızı alan yok olur; geriye kalan yeşil + mavi alan Bayes error'dur (en yüksek posterior'ı seçme kuralı).

### Classification Paradigms

![Discriminative vs Generative](../../../ML/fig/image103.png)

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

![Sport ve Informatics dokümanlarının binary matrisleri; vocabulary](../../../ML/fig/image105.png)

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
