---
course: NLP
course_title: "Natural Language Processing"
title: "Week 5 — Logistic Regression"
language: tr
source: NLP/10_week5_logistic_regression.md
covers:
  - "NB'den daha az \"naive\" bir classifier: logistic regression; generative vs. discriminative classifier'lar (kedi/köpek benzetmesi)."
  - "Feature'lar ve weight'ler, $z = w \\cdot x + b$, sigmoid ve decision boundary; sentiment örneğinde $z$ ve $P(+ \\mid x)$ hesabı."
  - "Learning: cross-entropy loss'un conditional maximum likelihood'dan türetilmesi, loss örneği."
  - "Optimization: convex loss, gradient descent (\"riverside\" benzetmesi), learning rate, SGD / batch / mini-batch."
  - "Probabilistic ML classifier'ın 4 bileşeni, train/test, LR'nin dezavantajları; NB vs. LR özeti."
sections:
  - {line: 50, title: "Can we have a less naïve classifier?"}
  - {line: 68, title: "Logistic Regression"}
  - {line: 75, title: "Generative and Discriminative Classifiers"}
  - {line: 98, title: "Binary Classification in Logistic Regression"}
  - {line: 112, title: "Features"}
  - {line: 139, title: "How to classify?"}
  - {line: 150, title: "From sum $z$ to probability"}
  - {line: 173, title: "Idea of Logistic Regression"}
  - {line: 190, title: "Sentiment classification with logistic regression"}
  - {line: 245, title: "Learning in Logistic Regression"}
  - {line: 261, title: "Loss function"}
  - {line: 331, title: "Optimization in Logistic Regression"}
  - {line: 412, title: "Mini-batch training"}
  - {line: 426, title: "Components of a probabilistic machine learning classifier"}
  - {line: 435, title: "Training and Test of Logistic Regression"}
  - {line: 487, title: "The disadvantages of LR"}
  - {line: 497, title: "Summary — NB vs. LR"}
  - {line: 514, title: "Learning goals (Week 5) — revisited"}
  - {line: 521, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 533, title: "Endüstride"}
  - {line: 540, title: "Pratik"}
  - {line: 551, title: "Kaynaklar"}
---

## Week 5 — Logistic Regression

**Bu bölümde:**

- NB'den daha az "naive" bir classifier: logistic regression; generative vs. discriminative classifier'lar (kedi/köpek benzetmesi).
- Feature'lar ve weight'ler, $z = w \cdot x + b$, sigmoid ve decision boundary; sentiment örneğinde $z$ ve $P(+ \mid x)$ hesabı.
- Learning: cross-entropy loss'un conditional maximum likelihood'dan türetilmesi, loss örneği.
- Optimization: convex loss, gradient descent ("riverside" benzetmesi), learning rate, SGD / batch / mini-batch.
- Probabilistic ML classifier'ın 4 bileşeni, train/test, LR'nin dezavantajları; NB vs. LR özeti.

> Ana kaynak: SLP3 Chapter 5 "Logistic Regression". Week 5 slaytları "Text Classification — Logistic Regression".

### Can we have a less naïve classifier?

Hatırlatma — Naïve Bayes:

$$
c_{\text{NB}} = \underset{c_j \in C}{\operatorname{argmax}}\ P(c_j) \prod_{x \in X} P(x \mid c_j)
$$

- Features are independent; likelihood ve prior ile $P(c \mid d)$'yi tahmin eder.
- Avantajları: kolay, hızlı, genelde iyi, **baseline**. Sorunu: naive → bağımsızlık varsayımı onu overconfident yapar (echo chamber).

**Daha az naive bir model:**

- NB, görece **az veriyle** çalışan iyi bir baseline.
- Daha fazla verimiz varsa daha iyi bir model kurabiliriz.
- **Daha fazla feature** kullanıp feature'lar arasındaki **bağımsızlık varsayımını bırakabiliriz** (LR'de korelasyonlu feature'lar ağırlıklar tarafından dengelenir).
- → **Logistic regression!**

### Logistic Regression

- Important analytic tool in natural and social sciences.
- **Baseline supervised machine learning tool for classification.**
- Is also **the foundation of neural networks** — tek bir sigmoid nöron = logistic regression.
- NB'de sınıfa ait olma olasılığını Bayes rule ile buluyorduk; LR'de **$P(c \mid d)$'yi doğrudan modelleriz**.

### Generative and Discriminative Classifiers

- **Logistic regression is a discriminative model:** verilen input $d$ için doğru $c$'yi yanlıştan **ayırt eder** (discriminates).
- **Naïve Bayes is a generative model:** olasılıkları kullanarak veri **üretebilir** — her sınıf için kelime örnekleyebilir.
- Diğer discriminative modeller: artificial neural networks, decision trees, support vector machines (SVMs).

**Benzetme — kedi ve köpek resimlerini ayırt etmek (ImageNet):**

| Generative classifier | Discriminative classifier |
|---|---|
| Kedi resminde ne olduğunun bir modelini kur: bıyıklar, kulaklar, gözler | Sadece köpekleri kedilerden ayırt etmeye çalış |
| Her resme bir olasılık ver: "bu resim ne kadar kedi-gibi?" | "Bak, köpeklerin tasması var!" |
| Köpek resimleri için de ayrı bir model kur | Geri kalan her şeyi yok say |
| Yeni resimde iki modeli de çalıştır, hangisi daha iyi uyuyor bak | Ayırt edici feature'a odaklan |

**Doğru sınıfı bulma:**

$$
\text{Naïve Bayes:}\quad \hat{c} = \underset{c \in C}{\operatorname{argmax}}\ \overbrace{P(d \mid c)}^{\text{likelihood}}\ \overbrace{P(c)}^{\text{prior}}
\qquad\qquad
\text{Logistic Regression:}\quad \hat{c} = \underset{c \in C}{\operatorname{argmax}}\ \overbrace{P(c \mid d)}^{\text{posterior}}
$$

### Binary Classification in Logistic Regression

- Given a series of input/output pairs $(x^{(i)}, y^{(i)})$.
- For each observation $x^{(i)}$:
    - we represent $x^{(i)}$ by a **feature vector** $[x_1, x_2, \ldots, x_n]$,
    - we compute an output: a predicted class $\hat{y}^{(i)} \in \{0, 1\}$.
- (Multinomial logistic regression: $\hat{y} \in \{0, 1, 2, 3, 4\}$ gibi çok sınıflı, softmax ile.)

**Logistic regression for one observation $x$:**

- Input observation: vector $x = [x_1, x_2, \ldots, x_n]$
- Weights: one per feature: $w = [w_1, w_2, \ldots, w_n]$
- Output: a predicted class $\hat{y} \in \{0, 1\}$

### Features

NB'deki gibi LR'de de feature'lar var, ama neyin feature sayıldığı farklı:

- **Naïve Bayes:**
    - Features = verideki doğrudan gözlenen öğeler, ör. dokümandaki kelimeler. **Feature ile data arasında fark yok.**
    - "good" kelimesi geçiyorsa bu kelimenin kendisi feature'dır; $P(\text{good} \mid c)$ doğrudan hesaplanır.
- **Logistic Regression:**
    - Features = hem **gözlenen veriye** hem de **sınıf $c$'ye** bağlı **fonksiyonlar**.
    - Ham gözlem yerine, verinin sınıflarla ilişkisine göre dönüştürülmüş/birleştirilmiş feature'lar kullanılabilir (ör. "good"un kendisi yerine, pozitif sınıftaki ağırlıklı önemini temsil eden bir fonksiyon).

#### Features in logistic regression

Üç sınıfımız olsun → feature vektörünün boyutu 3'ün katı olur, çünkü her feature'ı her sınıfla ilişkisi içinde ayrı temsil ederiz:

- $x_1$: contains("beach") & $c = 1$
- $x_2$: contains("beach") & $c = 2$
- $x_3$: contains("beach") & $c = 3$

Class 1'e ait ve "beach" içeren dokümanlarla eğitirken $x_1$ aktif olur, vb. Her feature $x_i$'nin training'de öğrenilen bir **weight** $w_i$'si var; $w_i$, $x_i$'nin **ne kadar önemli** olduğunu söyler. Eğitim sonrası:

| Feature | Weight | Yorum |
|---|---|---|
| $x_1$: contains("beach") & $c=1$ | $w_1 = +10$ | "beach" class 1 ile güçlü **pozitif** ilişkili |
| $x_2$: contains("beach") & $c=2$ | $w_2 = -10$ | "beach" class 2 ile güçlü **negatif** ilişkili (bu sınıf "beach"ten nadiren bahseder) |
| $x_3$: contains("beach") & $c=3$ | $w_3 = -2$ | Hafif negatif; class 3'ü pek etkilemiyor |

### How to classify?

- Her feature $x_i$ için weight $w_i$ önemini söyler (plus we'll have a **bias** $b$, a.k.a. intercept).
- Tüm ağırlıklı feature'ları ve bias'ı topla:

$$
z = \left(\sum_{i=1}^{n} w_i x_i\right) + b = w \cdot x + b
$$

- If this sum is **high**, we say $y = 1$; if **low**, then $y = 0$.

### From sum $z$ to probability

- "Sum is high"i nasıl formalize ederiz?
- Feature'lar ve weight'ler verildiğinde **olasılık** veren bir model istiyoruz: $P(y = 1 \mid x, w)$ ve $P(y = 0 \mid x, w)$.
- $z = w \cdot x + b$'yi alıp $(0, 1)$ aralığında bir olasılığa çeviren bir fonksiyon lazım. ($z$ ise $-\infty$ ile $+\infty$ arasında herhangi bir değer olabilir.)

#### Sigmoid function (logistic function)

$$
y = \sigma(z) = \frac{1}{1 + e^{-z}} = \frac{1}{1 + \exp(-z)}
$$

![Sigmoid fonksiyonu: herhangi bir z değerini (0, 1) aralığına sıkıştırır; z = 0'da 0.5](../../../NLP/fig/nlpA_sigmoid.png)

- $z \to +\infty$ iken $\sigma(z) \to 1$; $z \to -\infty$ iken $\sigma(z) \to 0$; $\sigma(0) = 0.5$.
- Ortası neredeyse lineer, uçlara doğru düzleşir → aykırı $z$ değerlerini 0 ya da 1'e "iter".
- İki olasılığın toplamı 1:

$$
P(y = 1 \mid x) = \sigma(w \cdot x + b), \qquad
P(y = 0 \mid x) = 1 - \sigma(w \cdot x + b) = \sigma(-(w \cdot x + b))
$$

### Idea of Logistic Regression

1. Eğitilmiş $w$ ve $b$ ile $w \cdot x + b$'yi hesapla.
2. Sigmoid'den geçir: $\sigma(w \cdot x + b)$.
3. Sonucu bir olasılık olarak yorumla.
4. Olasılığa göre sınıflandır — **decision boundary** 0.5:

$$
\hat{y} =
\begin{cases}
1 & \text{if } P(y = 1 \mid x) > 0.5 \\
0 & \text{otherwise}
\end{cases}
$$

($P > 0.5 \iff z > 0$, yani karar sınırı $w \cdot x + b = 0$ hiperdüzlemi → LR de bir **linear classifier**.)

### Sentiment classification with logistic regression

**Does $y = 1$ or $y = 0$?**

> *It's hokey. There are virtually no surprises, and the writing is second-rate. So why was it so enjoyable? For one thing, the cast is great. Another nice touch is the music. I was overcome with the urge to get off the couch and start dancing. It sucked me in, and it'll do the same to you.*

![Örnek film yorumundan çıkarılan 6 feature: pozitif/negatif lexicon sayıları, "no", 1./2. şahıs zamirleri, "!", log(kelime sayısı)](../../../NLP/fig/nlpA_lr_features.png)

| Var | Definition | Value |
|---|---|---|
| $x_1$ | count(positive lexicon words $\in$ doc) — enjoyable, great, nice | 3 |
| $x_2$ | count(negative lexicon words $\in$ doc) — hokey, second-rate | 2 |
| $x_3$ | 1 if "no" $\in$ doc, 0 otherwise | 1 |
| $x_4$ | count(1st and 2nd person pronouns $\in$ doc) — I, me, you | 3 |
| $x_5$ | 1 if "!" $\in$ doc, 0 otherwise | 0 |
| $x_6$ | $\ln(\text{word count of doc})$ | $\ln(66) = 4.19$ |

#### Calculate $z$

Ağırlıklar ve bias zaten eğitilmiş olsun: $w = [2.5, -5, -1.2, 0.5, 2, 0.7]$, $b = 0.1$.

$$
\begin{aligned}
z &= [2.5, -5, -1.2, 0.5, 2, 0.7] \cdot [3, 2, 1, 3, 0, 4.19] + 0.1 \\
  &= 7.5 - 10 - 1.2 + 1.5 + 0 + 2.933 + 0.1 = 0.833
\end{aligned}
$$

$$
P(+ \mid x) = P(y = 1 \mid x) = \sigma(0.833) = 0.70
$$

$$
P(- \mid x) = P(y = 0 \mid x) = 1 - \sigma(0.833) = 0.30
$$

→ **The text is positive sentiment!**

```python
import numpy as np

w = np.array([2.5, -5, -1.2, 0.5, 2, 0.7])
x = np.array([3, 2, 1, 3, 0, np.log(66)])   # ln(66) = 4.19
b = 0.1

z = w @ x + b
p_pos = 1 / (1 + np.exp(-z))                # sigmoid
print(round(z, 3), round(p_pos, 2), round(1 - p_pos, 2))   # 0.833 0.7 0.3

# cross-entropy loss: gerçek etiket y=1 ise ve y=0 olsaydı
print(round(-np.log(p_pos), 2), round(-np.log(1 - p_pos), 2))  # 0.36 1.2
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (slayttaki sayıları doğrular).

### Learning in Logistic Regression

**How do we learn $w$ and $b$?**

- Training data için etiketlerimiz var.
- $w$ ve $b$'yi, tahminimiz ile etiket arasındaki **mesafe minimum** olacak şekilde ayarlamak istiyoruz.
    - Mesafeyi nasıl hesaplarız? → **loss function** (cost function).
    - $w$ ve $b$'yi loss'u minimize edecek şekilde güncelleyen bir **optimization algorithm**.

**Learning components:**

| Bileşen | LR'de | Not |
|---|---|---|
| Loss function | **Cross-entropy loss** | LR'de ve neural network'lerde yaygın |
| Optimization algorithm | **Stochastic gradient descent** (SGD) | |

### Loss function

- $\hat{y} = \sigma(w \cdot x + b)$ ile gerçek $y$ arasındaki mesafeyi hesaplamamız lazım.
- Buna $L(\hat{y}, y)$ diyelim: tahminin gerçek etiketten ne kadar farklı olduğu.
- **Cross-entropy loss is a conditional maximum likelihood estimator (CMLE):** ağırlıkları ve bias'ı, **model altında doğru etiketleri en olası kılacak** şekilde seç.

#### From CMLE to loss function

**Goal:** maximize the probability of the correct label $p(y \mid x)$.

Hatırla: $P(y = 1 \mid x) = \hat{y}$, $P(y = 0 \mid x) = 1 - \hat{y}$. İki ayrık sonuç olduğu için (Bernoulli) olasılığı tek ifadeyle yazabiliriz:

$$
p(y \mid x) = \hat{y}^{\,y}\, (1 - \hat{y})^{1 - y}
$$

- $y = 1$ ise $p(y \mid x) = \hat{y}$.
- $y = 0$ ise $p(y \mid x) = 1 - \hat{y}$.

**Maximize $P(y \mid x)$ → minimize distance:**

1. Hesapları kolaylaştırmak için yine **log** al (log monoton, maksimum aynı yerde):

$$
\log p(y \mid x) = y \log \hat{y} + (1 - y) \log (1 - \hat{y})
$$

2. Minimize edilecek bir fonksiyon için **işaretini çevir**:

#### Cross-entropy loss function

$$
L_{\text{CE}}(\hat{y}, y) = -\log p(y \mid x) = -\left[\, y \log \hat{y} + (1 - y) \log (1 - \hat{y}) \,\right]
$$

$\hat{y} = \sigma(w \cdot x + b)$ yerine koyarsak:

$$
L_{\text{CE}}(\hat{y}, y) = -\left[\, y \log \sigma(w \cdot x + b) + (1 - y) \log \left(1 - \sigma(w \cdot x + b)\right) \,\right]
$$

$m$ örneklik training set için ortalama loss (minimize edilen):

$$
\text{Cost}(w, b) = \frac{1}{m} \sum_{i=1}^{m} L_{\text{CE}}\left(\hat{y}^{(i)}, y^{(i)}\right)
$$

#### Sentiment example — again

Loss'un şöyle olmasını istiyoruz:

- model tahmini doğruya **yakınsa küçük**,
- model **kafası karışıksa** (yanlışsa) **büyük**.

Yukarıdaki yorumun gerçek etiketi $y = 1$ (positive) olsun; model $P(+ \mid x) = 0.7$ verdi:

$$
L_{\text{CE}}(\hat{y}, y) = -\left[1 \cdot \log \sigma(w \cdot x + b) + 0\right] = -\log(0.70) = 0.36
$$

- Düşük loss → tahmin gerçek etiketle makul ölçüde uyumlu.

Gerçek etiket negatif ($y = 0$) olsaydı:

$$
L_{\text{CE}}(\hat{y}, y) = -\left[0 + 1 \cdot \log\left(1 - \sigma(w \cdot x + b)\right)\right] = -\log(0.30) = 1.2
$$

- Yüksek loss → model tahmini gerçek sınıfla uyuşmuyor. (log burada doğal logaritma $\ln$.)

### Optimization in Logistic Regression

#### How to go to the riverside?

- İşaretli noktadan nehir kenarına (en alçak yere) nasıl gidersin?
- Etrafına bak, **en dik eğimi** bul ve o yöne (aşağı) git.
- Sonunda nehre ulaşacağını um.
- Peki ya bir **vadide** (local minimum) takılıp kalırsan?

#### Our goal: minimize the loss

- **Logistic regression loss function is convex:**
    - Only has **one minimum** (global).
    - No risk of getting stuck in a local minimum.
- Gradient descent (nehir kenarını bulma stratejisi) kullanırsan minimumu bulman **garantili** (uygun learning rate ile).
- **Loss for neural networks is non-convex** → local minima var; optimizasyon için başka çözümler/teknikler gerekir (momentum, Adam, initialization…).

#### Intuition of gradient descent — single $w$

![Tek bir w için loss eğrisi: w¹'deki eğim negatif, bir gradient descent adımı w'yu w_min'e doğru (sağa) götürür](../../../NLP/fig/nlpA_gradient_descent.png)

- $w^1$ noktasındayız; minimuma ($w^{\min}$, goal) ulaşmak için sağa mı sola mı gitmeliyiz?
- $w^1$'de loss'un **eğimi negatif** → eğimin **tersi** yönde, yani **sağa** git (w'yu artır). Bir gradient descent adımı bizi minimuma yaklaştırır.

#### Gradients

- **The gradient of a function of many variables is a vector pointing in the direction of the greatest increase in a function.**
- **Gradient descent:** loss fonksiyonunun mevcut noktadaki gradient'ini bul ve **ters yönde** hareket et.

#### Each step size — learning rate

- Bulunan yönde ne kadar büyük adım atacağımıza **learning rate** $\eta$ ile karar veririz.
- Her hareket learning rate ile ağırlıklanır; learning rate yüksekse adım da büyük.

$$
w^{t+1} = w^{t} - \eta \frac{d}{dw} L\left(\sigma(w \cdot x + b), y\right)
$$

- $\frac{d}{dw} L$: $t$ noktasındaki eğim (slope of the loss at $w^t$).

#### Real gradients

- Yukarıdaki örnek tek bir $w$ değeri içindi.
- Gerçekte feature vektöründeki **her feature için bir weight** var → çok boyutlu optimizasyon.
- Gradient'i hesaplamak için loss'un **her bir $w_j$'ye göre partial derivative**'ini al:

$$
\nabla_{w} L = \left[\frac{\partial L}{\partial w_1}, \frac{\partial L}{\partial w_2}, \ldots, \frac{\partial L}{\partial w_n}, \frac{\partial L}{\partial b}\right]
$$

![İki boyutlu (w, b) loss yüzeyi: kırmızı noktadaki gradient vektörü ve gradient descent'in gideceği ters yön (kırmızı ok)](../../../NLP/fig/nlpA_book_slp3_fig4_4.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 4.4 — [Chapter 4 "Logistic Regression and Text Classification" PDF](https://web.stanford.edu/~jurafsky/slp3/4.pdf)

Tek $w$'li eğrinin iki boyutlu hâli: loss artık $w$ ve $b$'nin fonksiyonu olan bir yüzey. Gradient, yüzeyin en dik **yükseldiği** yönü gösteren vektör; kırmızı ok onun tersi, yani bir adımda gidilen yön. Gerçek modelde aynı şey $n+1$ boyutta oluyor.

Cross-entropy + sigmoid için bu türev çok sade çıkar (SLP3 5.10):

$$
\frac{\partial L_{\text{CE}}}{\partial w_j} = \left[\sigma(w \cdot x + b) - y\right] x_j = (\hat{y} - y)\, x_j,
\qquad
\frac{\partial L_{\text{CE}}}{\partial b} = \hat{y} - y
$$

- Sezgi: gradient = **tahmin hatası** ($\hat{y} - y$) × **o feature'ın değeri**. Hata büyükse ve feature aktifse ağırlık çok değişir.

Güncelleme (vektör hâlinde): $\theta^{t+1} = \theta^{t} - \eta \nabla_{\theta} L\left(f(x; \theta), y\right)$, burada $\theta = (w, b)$.

![STOCHASTIC GRADIENT DESCENT algoritması: her training örneği için tahmin, loss, gradient ve θ ← θ − ηg güncellemesi](../../../NLP/fig/nlpA_book_slp3_fig4_5.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 4.5 — [Chapter 4 "Logistic Regression and Text Classification" PDF](https://web.stanford.edu/~jurafsky/slp3/4.pdf)

Algoritma yukarıdaki güncelleme kuralını döngüye koyuyor: rastgele sırayla tek bir $(x^{(i)}, y^{(i)})$ al, $\hat{y}^{(i)}$'yi hesapla, gradient $g$'yi bul ve $\theta$'yı $-\eta g$ yönünde kaydır. Her adımda tek örnek kullandığı için **stochastic**; aşağıdaki mini-batch bunun birkaç örneklik versiyonu.

#### Hyperparameters

- Learning rate bir **hyperparameter**:
    - **Too high:** learner büyük adımlar atar ve minimumu **overshoot** eder (üstünden atlar, hatta ıraksar).
    - **Too low:** learner minimuma ulaşmak için **çok uzun** sürer.
- Hyperparameter'lar algoritma tasarımcısı tarafından dikkatle seçilir (genelde dev set üzerinde) — **öğrenilmezler**. (Parametreler $w, b$ ise öğrenilir.)

### Mini-batch training

| Yöntem | Her güncellemede kullanılan veri | Özellik |
|---|---|---|
| **Stochastic gradient descent (SGD)** | Rastgele seçilmiş **tek** örnek | Gürültülü tek örnek yüzünden **choppy** (dengesiz, sık yön değiştiren) hareketler |
| **Batch gradient descent** | **Tüm** dataset | Stabil ve pürüzsüz yön, ama büyük veride hesaplama çok pahalı |
| **Mini-batch gradient descent** | $m$ örneklik küçük bir batch (ör. 32, 64, 512, 1024) | İkisinin arası: stabilite + verimlilik |

Mini-batch'in avantajları:

- Stabilite ve verimlilik arasında denge.
- SGD'nin choppiness'ini azaltırken hesaplama verimliliğini korur.
- Pratikte (özellikle deep learning'de) en yaygın yöntem: **parallel computation** (GPU'da vektörize) ve daha hızlı convergence sağlar.

### Components of a probabilistic machine learning classifier

Given $m$ input/output pairs $(x^{(i)}, y^{(i)})$:

1. **A feature representation of the input.** Her input $x^{(i)}$ için bir feature vektörü $[x_1, x_2, \ldots, x_n]$. Feature $j$ for input $x^{(i)}$ is $x_j$, more completely $x_j^{(i)}$, or sometimes $f_j(x)$.
2. **A classification function** that computes $\hat{y}$, the estimated class, via $p(y \mid x)$ — like the **sigmoid** or **softmax** functions.
3. **An objective function for learning**, like **cross-entropy loss**.
4. **An algorithm for optimizing the objective function:** **stochastic gradient descent**.

### Training and Test of Logistic Regression

- **Training:** $w$ ve $b$'yi stochastic gradient descent ve cross-entropy loss ile öğren.
- **Test:** Bir test örneği $x$ için öğrenilmiş $w$ ve $b$ ile $p(y \mid x)$'i hesapla, hangi etiketin ($y = 1$ veya $y = 0$) olasılığı yüksekse onu döndür.

#### scikit-learn ile

`LogisticRegression` (scikit-learn 1.10 dokümantasyonundaki örnek):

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

> Kaynak: [LogisticRegression — scikit-learn 1.10.0 documentation](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) — `sklearn.linear_model.LogisticRegression`, Examples

- Iris 3 sınıflı → bu **multinomial** LR (softmax); `predict_proba` her sınıf için olasılık verir, satır toplamı 1.
- scikit-learn varsayılan olarak **L2 regularization** uygular (overfitting'e karşı ağırlıkları küçük tutar; 1.10'da güç `alpha` ile ayarlanıyor, eski sürümlerde `C = 1/alpha`).

Metin için aynı 20 Newsgroups pipeline'ında classifier'ı **SGD ile eğitilen** bir lineer modelle değiştirmek — tutorial hinge loss (linear SVM) kullanıyor:

```python
>>> from sklearn.linear_model import SGDClassifier
>>> text_clf = Pipeline([
...     ('vect', CountVectorizer()),
...     ('tfidf', TfidfTransformer()),
...     ('clf', SGDClassifier(loss='hinge', penalty='l2',
...                           alpha=1e-3, random_state=42,
...                           max_iter=5, tol=None)),
... ])

>>> text_clf.fit(twenty_train.data, twenty_train.target)
Pipeline(...)
>>> predicted = text_clf.predict(docs_test)
>>> np.mean(predicted == twenty_test.target)
0.9101...
```

> Kaynak: [Working With Text Data — scikit-learn 1.3](https://scikit-learn.org/1.3/tutorial/text_analytics/working_with_text_data.html) — scikit-learn tutorial

- `loss='hinge'` yerine `loss='log_loss'` yazarsan aynı pipeline **SGD ile eğitilen logistic regression** olur (cross-entropy loss); `penalty='l2'` regularization, `alpha` onun gücü, `max_iter` epoch sayısı.
- Aynı veride MultinomialNB %83.5, SGD tabanlı lineer model %91 accuracy aldı — "daha fazla veri + ağırlıklı feature'lar" avantajı.

### The disadvantages of LR

- **Requires multiple iterations over data:** gradient descent gibi iteratif yöntemler veride birden çok geçiş (**epoch**) gerektirir → eğitim süresi artar.
- **More processing power and time** needed to train weights: gradient hesaplayıp ağırlıkları yakınsayana kadar tekrar tekrar güncellemek gerekir. (NB ise tek geçişte sayarak eğitilir.)
- **Less robust when test data is very different from training data:** NB daha robust.
    - LR'de feature'lar ağırlıklı olduğu için model bazı feature'lara **aşırı güvenebilir**.
    - Örnek: Sentiment training verisi bolca **emoticon** içeriyor → emoticon'lar çok iyi bir predictor olduğu için ağırlığın çoğu onlara verilir.
    - Test verisinde emoticon yoksa model kalan feature'larla nasıl sınıflandıracağını bilemez.
    - NB her feature'ı bağımsız ele aldığı için farklı feature dağılımlarıyla daha iyi baş eder.

### Summary — NB vs. LR

- Text classification için iki temel yöntem: **Naïve Bayes** ve **Logistic Regression**.
- Farklı bağımsızlık varsayımları, farklı training gereksinimleri.
- İkisi de her görevde **temel benchmark** olarak kullanılır ve hazır kütüphaneleri var.
- **Feature selection is really important.**

| | Naïve Bayes | Logistic Regression |
|---|---|---|
| Model tipi | Generative: $P(d \mid c)P(c)$ | Discriminative: $P(c \mid d)$ doğrudan |
| Feature bağımsızlığı | Varsayar (conditional independence) | Varsaymaz; korelasyonlu feature'ları ağırlıklar dengeler |
| Eğitim | Sayma (MLE + smoothing), tek geçiş, çok hızlı | Cross-entropy + SGD, çok epoch |
| Veri ihtiyacı | Az veriyle iyi çalışır | Daha çok veriyle daha iyi |
| Kalibrasyon | Overconfident olabilir | Daha iyi kalibre olasılıklar |
| Domain shift | Daha robust | Belirli feature'lara aşırı güvenebilir |
| Karar sınırı | Lineer (log uzayında) | Lineer |

### Learning goals (Week 5) — revisited

1. Describe classification tasks.
2. Understand how classification works.
3. Apply Naïve Bayes classifiers to a classification task.
4. Apply logistic regression to a classification task.

### Sık yapılan hatalar / sınav tuzakları

- $z$ hesabında **bias'ı eklemeyi unutmak** ($+0.1$); $\ln(66)$ gibi log feature'ı doğal log'dur.
- $\sigma(z)$, $P(y=1 \mid x)$'tir; $P(y=0 \mid x) = 1 - \sigma(z)$. Decision boundary $P = 0.5 \iff z = 0$.
- Cross-entropy loss **negatif** log-likelihood'dur: doğru sınıfa yüksek olasılık → **düşük** loss. $-\ln 0.7 = 0.36$, $-\ln 0.3 = 1.2$.
- Gradient en hızlı **artış** yönünü gösterir; gradient descent **ters** yönde gider ($w - \eta \nabla L$).
- LR loss'u **convex** (tek global minimum); neural network loss'u **non-convex**.
- Learning rate hyperparameter'dır, öğrenilmez; weight'ler ve bias parametredir, öğrenilir.
- SGD = tek örnek; batch = tüm veri; mini-batch = arası. "Stochastic" kelimesi rastgele seçilen örnekten gelir.
- "LR, NB'den her zaman iyidir" yanlış: az veride ve domain shift'te NB daha iyi olabilir.
- Generative/discriminative karışıklığı: NB generative (veri üretebilir), LR discriminative.

### Endüstride

- **Baseline:** TF-IDF + `LogisticRegression` hâlâ en güçlü klasik text classification baseline'ı; çoğu Kaggle/endüstri projesinde transformer'dan önce ilk denenen model.
- **Ölçek:** `SGDClassifier(loss="log_loss")` + `HashingVectorizer` ile out-of-core (veriyi parça parça) eğitim; Vowpal Wabbit benzeri online learning.
- **Neural network'lerin temeli:** Transformer classifier'ın son katmanı (classification head) bir **softmax/logistic regression**; fine-tuning'de aynı cross-entropy loss ve mini-batch SGD/Adam kullanılır (PyTorch `nn.BCEWithLogitsLoss`, `nn.CrossEntropyLoss`).
- **Yorumlanabilirlik:** LR ağırlıkları doğrudan feature önemini verir; regüle edilen sektörlerde (finans, sağlık) tercih sebebi.

### Pratik

1. **(Slayt)** $w = [2.5, -5, -1.2, 0.5, 2, 0.7]$, $b = 0.1$, $x = [3, 2, 1, 3, 0, 4.19]$ için $z$, $P(+ \mid x)$ ve sınıf?
    - **Cevap:** $z = 0.833$, $P(+ \mid x) = 0.70$, positive.
2. Aynı örnekte gerçek etiket $y=1$ ise ve $y=0$ ise cross-entropy loss?
    - **Cevap:** $0.36$ ve $1.2$.
3. **(Week 6 Tophat)** Naïve Bayes ile Logistic Regression arasındaki farklardan biri nedir?
    - **Cevap (biri yeterli):** NB generative, LR discriminative; NB feature bağımsızlığı varsayar, LR varsaymaz; NB sayarak tek geçişte eğitilir, LR SGD ile iteratif; LR daha çok veri ister, NB domain shift'e daha robust.
4. Tek bir $w$ için loss'un $w^1$'deki eğimi negatifse gradient descent $w$'yu hangi yöne götürür?
    - **Cevap:** Pozitif yöne (sağa), çünkü $w^{t+1} = w^t - \eta \cdot (\text{negatif}) > w^t$.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 5: Logistic Regression. <https://web.stanford.edu/~jurafsky/slp3/>
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft, August 2026), Chapter 4 "Logistic Regression and Text Classification" (güncel taslaktaki numara; Figure 4.4–4.5 buradan). <https://web.stanford.edu/~jurafsky/slp3/4.pdf>
- Ng, A. Y. & Jordan, M. I. (2001). On Discriminative vs. Generative Classifiers: A comparison of logistic regression and naive Bayes. *NeurIPS 2001*. <https://papers.nips.cc/paper/2001/hash/7b7a53e239400a13bd6be6c91c4f6c4e-Abstract.html>
- Wang, S. & Manning, C. D. (2012). Baselines and Bigrams: Simple, Good Sentiment and Topic Classification. *ACL 2012*. <https://aclanthology.org/P12-2018/>
- scikit-learn `LogisticRegression`: <https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html>
- scikit-learn, Working With Text Data: <https://scikit-learn.org/1.3/tutorial/text_analytics/working_with_text_data.html>
