---
course: ML
course_title: "Machine Learning (CS 412)"
title: "Week 7 — Support Vector Machine (SVM)"
language: tr
source: ML/07_week7_svm.md
covers:
  - "Binary classification ve linear classifier $f(\\mathbf{x}) = \\mathbf{w}^T\\mathbf{x} + b$"
  - "Maximum margin, support vectors, margin genişliği $2/\\lVert\\mathbf{w}\\rVert$ ve hard-margin optimizasyonu"
  - "Noisy data: slack variables, soft margin, $C$ parametresi ve hinge loss"
  - "Non-linear SVM: feature map $\\Phi$, primal vs dual, kernel trick (linear, polynomial, RBF)"
  - "RBF SVM'de $C$ ve $\\sigma$'nın etkisi; multi-class SVM (one-vs-rest)"
sections:
  - {line: 48, title: "Overview of Binary Classification"}
  - {line: 68, title: "Linear Classifiers"}
  - {line: 83, title: "Finding the Best Weight Vector $\\mathbf{w}$"}
  - {line: 90, title: "Maximum Margin Solution"}
  - {line: 96, title: "Classifier Margin"}
  - {line: 109, title: "Support Vector Machine (SVM)"}
  - {line: 136, title: "SVM Sketch Derivation"}
  - {line: 153, title: "SVM Optimization"}
  - {line: 178, title: "Dataset with Noise"}
  - {line: 194, title: "Slack Variables"}
  - {line: 204, title: "Soft Margin Solution"}
  - {line: 224, title: "Optimization and the Hinge Loss"}
  - {line: 252, title: "Non-Linear SVMs"}
  - {line: 285, title: "Primal Classifier in Feature Space"}
  - {line: 309, title: "Dual Classifier in Transformed Feature Space"}
  - {line: 359, title: "Kernel Trick"}
  - {line: 448, title: "SVM Classifier with Gaussian Kernel (RBF SVM)"}
  - {line: 572, title: "Çok Sınıflı Sınıflandırma (Multi-class): İstediğimiz Şey Nedir?"}
  - {line: 578, title: "İkili Sınıflandırıcılarla Çok Sınıflı Sınıflandırma"}
  - {line: 615, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 625, title: "Endüstride"}
  - {line: 631, title: "Kaynaklar"}
---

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

![Sol: linearly separable, sağ: non-linearly separable veri](../../../ML/fig/image110.png)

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

![Linear classifier: f(x) = 0 sınırı](../../../ML/fig/image111.png)

### Finding the Best Weight Vector $\mathbf{w}$

- In linear classification, selecting the optimal weight vector $\mathbf{w}$ is essential for effective separation of the classes.
- Many separating lines are possible for a binary problem, but not all of them provide optimal separation (soldaki doğru noktalara çok yakın geçiyor).

![İki farklı ayırıcı doğru](../../../ML/fig/image112.png)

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

![Classifier margin (mavi bant)](../../../ML/fig/image113.png)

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

![Support vectors, w ve b/||w||](../../../ML/fig/image114.png)

![SVM'in orijinal paper'ındaki ayrılabilir örnek: optimal hyperplane (kesikli), optimal margin ve gri karelerle işaretli support vector'ler.](../../../ML/fig/paper_cortes1995_fig2.png)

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

![Margin width M = 2/|w|](../../../ML/fig/image116.png)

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

![Bir mavi nokta kırmızıların arasında: noisy veri](../../../ML/fig/image119.png)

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

![Slack variables: margin violation ve misclassified point](../../../ML/fig/image120.png)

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

![C = ∞ (hard margin) vs C = 10 (soft margin)](../../../ML/fig/image122.png)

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

![Kartezyen → polar dönüşüm](../../../ML/fig/image126.png)

**Solution 2: Map data to higher dimensions**

- Map the data to a higher-dimensional space where it may become linearly separable:

$$
\Phi: \begin{pmatrix} x_1 \\ x_2 \end{pmatrix} \mapsto \begin{pmatrix} x_1^2 \\ x_2^2 \\ \sqrt{2}\,x_1x_2 \end{pmatrix}, \qquad \mathbb{R}^2 \to \mathbb{R}^3
$$

- In 3D, the data becomes linearly separable (bir düzlemle).
- The classifier in the transformed space is $f(\mathbf{x}) = \mathbf{w}^T\Phi(\mathbf{x}) + b$, where $\Phi(\mathbf{x})$ is called a **feature map**.

![R² → R³ dönüşüm ve ayırıcı düzlem](../../../ML/fig/image127.png)

![Φ: R^d → R^D, feature space'te f(x) = 0](../../../ML/fig/image128.png)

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

![Cortes & Vapnik'in d = 2 polynomial kernel ile düzlemde kurduğu iki karar sınırı; çift halkalı noktalar support pattern'ler, çarpılar hatalar.](../../../ML/fig/paper_cortes1995_fig5.png)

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

![Gaussian kernel'li SVM: kalın çizgi decision boundary, ince çizgiler margin sınırları ve sabit y(x) contour'ları; yeşil halkalı noktalar support vector'ler.](../../../ML/fig/book_prml_fig7_2.png)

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

![σ = 1.0, C = ∞](../../../ML/fig/image141.png)

![σ = 1.0, C = 100](../../../ML/fig/image142.png)

**Parameter $\sigma$ (width of the Gaussian kernel):**

- $\sigma$ controls the spread of the kernel, i.e., the influence range of each support vector.
- **Smaller $\sigma$** → narrower Gaussian → the classifier behaves more like a **nearest-neighbor** classifier, considering only very close points (boundary daha kıvrımlı; $\sigma = 0.25$'te support vector sayısı 18'e çıkıyor → overfitting riski).
- $\sigma = 1$ gives a balance between local and global influence in these figures.

![σ = 0.25, C = ∞](../../../ML/fig/image143.png)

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

![One-vs-rest: 1 vs 2&3, 2 vs 1&3, 3 vs 1&2 ve max_k f_k(x) bölgeleri](../../../ML/fig/image144.png)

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
