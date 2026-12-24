---
course: ML
course_title: "Machine Learning (CS 412)"
title: "Week 8 — Introduction to Neural Networks"
language: tr
source: ML/08_week8_neural_networks.md
covers:
  - "Biyolojik nöron → artificial neuron; feed-forward vs recurrent network'ler"
  - "Perceptron ile Boolean fonksiyonlar (AND, OR, NOT, XNOR), XOR problemi, perceptron learning rule ve batch perceptron"
  - "Gradient descent, multilayer perceptron, forward propagation ve backpropagation (sayısal örneklerle)"
  - "Activation function'lar (sigmoid, tanh, ReLU, Leaky ReLU, ELU), binary/categorical cross-entropy ve softmax"
  - "CNN: convolution, padding, stride, pooling, parametre hesabı; LeNet-5, AlexNet, VGG, GoogLeNet, ResNet"
  - "Data augmentation, transfer learning, Vision Transformer, CLIP ve dimensionality reduction yöntemleri"
sections:
  - {line: 56, title: "Biological Inspiration"}
  - {line: 64, title: "Artificial Neuron"}
  - {line: 88, title: "Network Structures"}
  - {line: 101, title: "Representing Boolean Functions"}
  - {line: 126, title: "Feed Forward Example"}
  - {line: 149, title: "Perceptronların İfade Yeteneği"}
  - {line: 204, title: "Multilayer Perceptrons (MLPs)"}
  - {line: 217, title: "Perceptron Öğrenme Kuralı"}
  - {line: 231, title: "Batch Perceptron"}
  - {line: 258, title: "Gradient Descent"}
  - {line: 286, title: "Çok Katmanlı Perceptron ve Forward Propagation"}
  - {line: 341, title: "Backpropagation"}
  - {line: 430, title: "Activation Functions"}
  - {line: 512, title: "Loss Functions: Binary Cross-Entropy"}
  - {line: 544, title: "SoftMax Fonksiyonu"}
  - {line: 564, title: "Categorical Cross-Entropy"}
  - {line: 634, title: "Convolutional Neural Networks (CNN)"}
  - {line: 709, title: "Padding ve Stride"}
  - {line: 754, title: "Pooling Layer"}
  - {line: 832, title: "CNN Mimarileri"}
  - {line: 924, title: "Ön İşleme ve Data Augmentation (AlexNet)"}
  - {line: 943, title: "Transfer Learning"}
  - {line: 1004, title: "Transformers for Images"}
  - {line: 1030, title: "CLIP — Dil-Görüntü Contrastive Ön Eğitimi"}
  - {line: 1046, title: "Dimensionality Reduction Yöntemleri"}
  - {line: 1056, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 1068, title: "Endüstride"}
  - {line: 1074, title: "Kaynaklar"}
---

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

![Yaygın activation function'lar: tanım ve grafikler](../../../ML/fig/image146.png)

### Network Structures

- **Feed-forward networks**
  - **Tanım:** İç durumu (state) olmayan ağlar; belirli bir fonksiyonu uygular. Veri girişten çıkışa doğru **tek yönlü** hareket eder.
  - **Örnekler:**
    - **Single-layer perceptron:** tek katmanlı yapay sinir ağı.
    - **Multi-layer perceptron:** giriş, gizli (hidden) ve çıkış katmanlarına sahip çok katmanlı ağ.
- **Recurrent networks**
  - **Tanım:** Geçmiş bilgiyi veya bir durumu tutabilen ağlar; nöronlar arasındaki bağlantılar **döngü** içerir.
  - **Özellik:** Zaman içindeki (sıralı) veriyi işler ve önceki durumların hatırlanmasını sağlar.

![Feed-forward vs recurrent network](../../../ML/fig/image147.png)

### Representing Boolean Functions

**Çalışma şekli:** Giriş değerleri ağırlıklarla çarpılır ve bias eklenir. Toplam bir eşiği (0) aşarsa çıkış 1, aksi hâlde 0 olur (step ya da $\sigma$ ile: büyük pozitif → $\approx 1$, büyük negatif → $\approx 0$).

![AND, OR, NOT ve (NOT x1) AND (NOT x2) perceptron'ları](../../../ML/fig/image148.png)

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

![Feed forward örnek ağı: 1, 2 → 3, 4 → 5](../../../ML/fig/image149.png)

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

![AND / OR / NOT için perceptron ağırlıkları; XOR'da tek doğru yok](../../../ML/fig/image150.png)

**XOR fonksiyonu ve problemi:**

- **XOR (exclusive or):** girişler farklı olduğunda çıktı 1, aynı olduğunda 0.
- Tek bir perceptron XOR'u temsil **edemez**.
- **Sebep:** XOR **lineer olarak ayrılamaz** — tek bir doğru ile dört noktayı iki sınıfa ayırmak mümkün değildir.
- **Çözüm:** Katman eklemek. Örneğin XNOR = (AND) OR ((NOT $x_1$) AND (NOT $x_2$)) iki katmanla yazılır (Andrew Ng örneği):

![XNOR: AND ve NOR gizli birimleri + OR çıkışı](../../../ML/fig/image151.png)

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

![4 katmanlı MLP: a(1) … a(4)](../../../ML/fig/image154.png)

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

![Forward (kırmızı) ve backward (kesikli) geçiş: x → h → f → L](../../../ML/fig/image156.png)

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

![Backprop: δ2(2) = Θ12(2) δ1(3) + Θ22(2) δ2(3)](../../../ML/fig/image164.png)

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

![Sigmoid](../../../ML/fig/image166.png)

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

![4 katmanlı bir CNN'in CIFAR-10'da training error'ı: ReLU (düz çizgi) ve tanh (kesikli çizgi).](../../../ML/fig/paper_krizhevsky2012_fig1.png)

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

![Log loss, gerçek etiket = 1](../../../ML/fig/image173.png)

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

![Softmax katmanı: z_j = w_j^T x → olasılıklar (Berrin Yanıkoğlu)](../../../ML/fig/image178.png)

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

![5x5 giriş ve 3x3 kernel ile convolution örneği](../../../ML/fig/image183.png)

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

![Hubel & Wiesel: topographical mapping ve featural hierarchy](../../../ML/fig/image197.png)

### Padding ve Stride

![Kenarlara 1 piksel sıfır dolgusu (zero-padding)](../../../ML/fig/image199.png)

- **Örnek:** Giriş $7 \times 7$, filtre $3 \times 3$, stride 1, 1 piksel zero-padding:

$$
\text{Output size} = \frac{N - F + 2P}{S} + 1 = \frac{7 - 3 + 2 \times 1}{1} + 1 = 7
$$

- **Sonuç:** çıktı $7 \times 7$ kalır; padding sayesinde kenarlardaki bilgi kaybolmaz ve orijinal boyut korunur.
- **Pratikte kenarlara sıfır dolgu yaygındır:** stride 1 ve $F \times F$ filtre için $(F-1)/2$ zero-padding uzaysal boyutu korur: $F = 3 \to P = 1$, $F = 5 \to P = 2$, $F = 7 \to P = 3$.

![2D discrete convolution: i = 5, k = 3, s = 2, p = 1](../../../ML/fig/image202.png)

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

![Max pool, 2x2 filtre ve stride 2](../../../ML/fig/image192.png)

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

![LeNet-5 mimarisi: 32x32 giriş, C1–S2–C3–S4 convolution/subsampling katmanları, C5, F6 ve 10 çıkış.](../../../ML/fig/paper_lecun1998_fig2.png)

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

![AlexNet mimarisi: iki GPU'ya bölünmüş 5 conv ve 3 FC katmanı.](../../../ML/fig/paper_krizhevsky2012_fig2.png)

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

![Residual learning yapı taşı: iki weight layer F(x)'i öğrenir, identity shortcut x'i doğrudan ekler, çıkış F(x) + x.](../../../ML/fig/paper_he2016_fig2.png)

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

![Transfer: conv katmanları korunur, üstte shallow classifier (ör. SVM)](../../../ML/fig/image225.png)

- **Feature detection:** önceden eğitilmiş ağın **feature extractor** kısmı (conv1–conv3) kullanılır; fully connected katmanlar (fc1, fc2, softmax) kesilir; çıkan özellikler hedef veri üzerinde basit bir sınıflandırıcıyla (ör. SVM — Week 7) sınıflandırılır.

![Veri miktarına göre: feature extractor vs fine-tuning](../../../ML/fig/image227.png)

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
# Here the size of each output sample is set to 2.
# Alternatively, it can be generalized to ``nn.Linear(num_ftrs, len(class_names))``.
model_ft.fc = nn.Linear(num_ftrs, 2)

model_ft = model_ft.to(device)

criterion = nn.CrossEntropyLoss()

# Observe that all parameters are being optimized
optimizer_ft = optim.SGD(model_ft.parameters(), lr=0.001, momentum=0.9)
```

> Kaynak: [Transfer Learning for Computer Vision Tutorial — Finetuning the ConvNet](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html#finetuning-the-convnet) — PyTorch Tutorials 2.15 (scheduler satırı çıkarıldı; uyarlanmıştır)

```python
model_conv = torchvision.models.resnet18(weights='IMAGENET1K_V1')
for param in model_conv.parameters():
    param.requires_grad = False

# Parameters of newly constructed modules have requires_grad=True by default
num_ftrs = model_conv.fc.in_features
model_conv.fc = nn.Linear(num_ftrs, 2)

model_conv = model_conv.to(device)

criterion = nn.CrossEntropyLoss()

# Observe that only parameters of final layer are being optimized as
# opposed to before.
optimizer_conv = optim.SGD(model_conv.fc.parameters(), lr=0.001, momentum=0.9)
```

> Kaynak: [Transfer Learning for Computer Vision Tutorial — ConvNet as fixed feature extractor](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html#convnet-as-fixed-feature-extractor) — PyTorch Tutorials 2.15 (scheduler satırı çıkarıldı; uyarlanmıştır)

### Transformers for Images

**Pikseller üzerinde self-attention:**

1. Görüntü piksellere ayrılır ve düzleştirilir (piksel dizisi).
2. **(a) Autoregressive model:** pikselleri sırayla (soldan sağa, yukarıdan aşağı) işler; her piksel **kendinden önceki** piksellere bağlıdır; hedef sıradaki pikseli tahmin etmek. Tek yönlü bağlam sınırlıdır ve eğitim daha uzun sürebilir.
3. **(b) BERT benzeri model:** tüm pikseller arasında **eş zamanlı** self-attention; maskelenmiş pikseller diğer tüm piksellerle ilişkilendirilerek tahmin edilir. Daha geniş bağlam, ama tüm piksel çiftleri hesaba katıldığı için maliyet yüksek ($O(n^2)$).

**Vision Transformer (ViT)** (Dosovitskiy et al., 2020):

![ViT: patch'ler + position embedding + [class] token → Transformer](../../../ML/fig/image231.png)

1. **Görüntü parçalama:** görüntü $16 \times 16$ piksellik **patch**'lere bölünür; her biri $16 \times 16 \times 3 = 768$ boyutlu bir vektördür.
2. **Lineer projeksiyon:** patch'ler $D$ boyutlu vektörlere projekte edilir.
3. **Position embedding:** her pozisyon için öğrenilmiş $D$ boyutlu konum vektörü eklenir (sıralama bilgisi).
4. **Classification token:** ekstra, öğrenilen bir $D$ boyutlu token (NLP'deki [CLS] gibi) tüm patch'leri özetler.
5. **Transformer bloğu:** NLP Transformer'ı ile aynı yapı; patch'ler arası ilişkileri öğrenir.
6. **Lineer çıktı:** [CLS] çıktısı lineer projeksiyonla $C$ boyutlu sınıf skorlarına dönüştürülür.

![ViT vs ResNet (BiT): ön eğitim veri seti büyüdükçe ImageNet top-1](../../../ML/fig/image232.png)

- **Eksenler:** Y = ImageNet top-1 doğruluğu (%), X = ön eğitim veri seti: ImageNet (küçük), ImageNet-21k (daha büyük), JFT-300M (300 milyon görüntü).
- **Karşılaştırma:** gri bant **BiT** (Big Transfer, ResNet tabanlı) modellerinin aralığı; renkli noktalar ViT-B/32, ViT-B/16, ViT-L/32, ViT-L/16, ViT-H/14 (en büyük turuncu nokta).
- Sadece ImageNet ile ön eğitimde büyük ViT'ler ResNet'lerin **gerisinde** kalır (CNN'lerin inductive bias'ı — locality, translation equivariance — küçük veride avantajlı). Veri büyüdükçe ViT'ler yetişir ve JFT-300M'de ViT-H/14 en iyi sonucu verir.
- **Sonuç:** Vision Transformer'lar çok büyük veri setleriyle ön eğitildiğinde ResNet'lere eşit veya biraz daha yüksek doğruluk elde ediyor ve ölçeklendikçe doğruluk artıyor.

### CLIP — Dil-Görüntü Contrastive Ön Eğitimi

"Tamam, metinleri Transformer'larla kodlayabiliyoruz, görüntüleri de Transformer'larla kodlayabiliyoruz... Mimariler artık temelde aynı olduğuna göre, her iki modalitede tek bir modeli eğitebilir miyiz?"

- **OpenAI CLIP** (Radford et al., 2021): web'den **400 milyon (görüntü, metin)** çifti toplanır.
- Basit bir **contrastive loss** ile bir **image encoder** ve bir **text encoder** eğitilir: bir görüntü ve metin koleksiyonu verildiğinde, hangi (görüntü, metin) çiftlerinin gerçekten veri setinde birlikte yer aldığını tahmin et.

![1. Contrastive pre-training: N×N benzerlik matrisi](../../../ML/fig/image233.png)

1. **Contrastive pre-training:** "pepper the aussie pup" → text encoder → $T_1, T_2, \dots, T_N$; görüntüler → image encoder → $I_1, I_2, \dots, I_N$. $N \times N$ matriste her çiftin benzerliği $I_i \cdot T_j$ hesaplanır; köşegen (doğru çiftler) yüksek, diğerleri düşük olacak şekilde eğitilir.

![2–3. Etiket metninden sınıflandırıcı ve zero-shot tahmin](../../../ML/fig/image234.png)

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
