---
course: DL
course_title: "Deep Learning"
title: "Lecture 4 — The MLP and the Backpropagation Algorithm"
language: tr
source: DL/04_mlp_and_backpropagation.md
covers:
  - "Perceptron'un sorunlarından multilayer perceptron'a (MLP): tarihçe, yapı kuralları, hidden layer'lar, universality"
  - "Activation function'lar: sigmoid, tanh, ReLU ailesi, ELU, Swish, GELU, Softplus ve neden non-linear olmak zorundalar"
  - "Error'dan loss'a: Maximum Likelihood Estimation, negative log-likelihood, MSE / binary CE / categorical CE'nin türetilmesi"
  - "Network topology seçimi ve regularization (L1, L2, elastic net, dropout)"
  - "Backpropagation: chain rule, adım adım sayısal örnek, hidden neuron'lar için recursive formül, vanishing / exploding gradient"
  - "Weight initialization: neden önemli, Xavier (Glorot) ve Kaiming (He) init"
  - "(Slayt kaynakları: E. Aptoula, slide credits Stanley Chan; loss bölümü S. Prince, *Understanding Deep Learning* Bölüm 5'ten; init deneyleri CS231n'den.)"
sections:
  - {line: 45, title: "4.1 Hatırlatma: perceptron'un sorunları"}
  - {line: 67, title: "4.2 Multilayer perceptron (MLP) = feedforward neural network"}
  - {line: 152, title: "4.3 Activation function — MLP'nin anahtar bileşeni"}
  - {line: 337, title: "4.4 Error'dan loss'a"}
  - {line: 592, title: "4.5 Network topology'sine karar vermek"}
  - {line: 603, title: "4.6 Regularization'ın önemi"}
  - {line: 657, title: "4.7 Backpropagation: MLP için gradient descent"}
  - {line: 917, title: "4.8 Weight initialization"}
  - {line: 1015, title: "4.9 Büyük resim: 2010 öncesi ve sonrası"}
  - {line: 1030, title: "4.10 Ek: cross-entropy türevi"}
  - {line: 1053, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 1069, title: "Endüstride"}
  - {line: 1079, title: "Pratik"}
  - {line: 1090, title: "Kaynaklar"}
---

## Lecture 4 — The MLP and the Backpropagation Algorithm

**Bu bölümde:**

- Perceptron'un sorunlarından multilayer perceptron'a (MLP): tarihçe, yapı kuralları, hidden layer'lar, universality
- Activation function'lar: sigmoid, tanh, ReLU ailesi, ELU, Swish, GELU, Softplus ve neden non-linear olmak zorundalar
- Error'dan loss'a: Maximum Likelihood Estimation, negative log-likelihood, MSE / binary CE / categorical CE'nin türetilmesi
- Network topology seçimi ve regularization (L1, L2, elastic net, dropout)
- Backpropagation: chain rule, adım adım sayısal örnek, hidden neuron'lar için recursive formül, vanishing / exploding gradient
- Weight initialization: neden önemli, Xavier (Glorot) ve Kaiming (He) init

- (Slayt kaynakları: E. Aptoula, slide credits Stanley Chan; loss bölümü S. Prince, *Understanding Deep Learning* Bölüm 5'ten; init deneyleri CS231n'den.)

### 4.1 Hatırlatma: perceptron'un sorunları

- Lineer ayrılamayan (non-linearly separable) dataset'lerle başa çıkamaz (XOR).
- Training sırasına (data order) duyarlı.
- Initialization'a duyarlı.

#### Tarihçe: ilk AI winter

- 1969'da Minsky & Papert *Perceptrons: An Introduction to Computational Geometry* kitabını yayınladı. Perceptron'ların sadece **linearly separable** fonksiyonları temsil edebildiğini, aksi halde başarısız olduğunu gösterdiler (ör. XOR).
  - Mantık: CPU'ların sürekli hesapladığı basit bir XOR'u bile temsil edemiyorsa, insan beyninin yüksek seviyeli soyut işlemlerini nasıl temsil edecek?
- Sonuçları yanlışlıkla "bundan sonra ilerleme mümkün değil" diye yorumlandı, ilgi azaldı: **AI winter** başladı.
  - Söylentiye göre bu Rosenblatt'ın erken ölümüne (43 yaşında, 1971) katkıda bulundu. Minsky, Rosenblatt'ın çocukluktan tanıdığıydı (ikisi de Bronx High School of Science).
- Multiple layer'ı düşünmüşler miydi? Evet. Minsky & Papert perceptron'un çok katmana genişletilebileceğini biliyorlardı; kitapta çok katmanlı versiyonun "kısır" (sterile) olacağı yönündeki sezgisel yargılarının araştırılması gerektiğini yazdılar.
  - Kötü haber: 1969'da çok katmanlı network'ler için ne bir **öğrenme algoritması** ne de bir **convergence teoremi** biliniyordu.

#### MLP'nin çözmesi gereken iki problem

1. **Credit assignment:** Yanlış bir sınıflandırmada suçu (veya krediyi), sayısı çok olabilen ağırlıklar arasında öğrenme algoritması nasıl paylaştıracak?
2. Böyle bir network yararlı **higher-order feature**'ları nasıl öğrenecek?

- Bu problemler **1974'te Werbos** (doktora tezi) tarafından çözüldü ve **1986'da Rumelhart, Hinton & Williams** ile meşhur oldu (backpropagation). Bu, alanda devasa bir araştırma dalgası başlattı; ilk neural AI winter bitti.

### 4.2 Multilayer perceptron (MLP) = feedforward neural network

- MLP genelde birden çok perceptron'dan oluşan birden çok layer'dan oluşur. **Her nöron bir perceptron.**

![MLP: input layer, iki hidden layer, output layer; her hidden/output nöronu bir perceptron (sabit 1 + ağırlıklı toplam + activation)](../../../DL/fig/l04_p007_1.png)

- **Neden "hidden"?** Çünkü bir örnek için o nöronların **olması gereken output'unu bilmiyoruz**. Output layer için label var, hidden layer için yok.

#### MLP kurma kuralları

- Her nöronun output'u bir sonrakinin input'u:

$$
o_j = \sigma(net_j) = \sigma\Big(\sum_{k=1}^{n} w_{kj}\, o_k\Big)
$$

  - $o_k$: önceki layer'daki $k$. nöronun output'u, $w_{kj}$: $k$'dan $j$'ye giden kenarın ağırlığı, $net_j$: ağırlıklı toplam (pre-activation).
- Aynı layer içinde bağlantı yok.
- Her layer sadece hemen sonraki layer'a bağlanır; **skip connection yok** (ResNet bunu sonra bozacak, Lecture 6).
- Ardışık layer'lar arasında **fully connected**.
- Sadece ileri bağlantılar (input → output), geri bağlantı yok. Adı buradan: **feedforward network**.
- İstediğin kadar hidden layer ekleyebilirsin; her hidden layer yeni bir ağırlık kümesi (matris) getirir.

#### Ağırlıklar matris olarak

- Her hidden nöron bir perceptron'un output'u, dolayısıyla input'larına bağlı. Bir layer'ın tamamı tek matris çarpımı:

$$
\begin{bmatrix} h^1_1 \\ h^1_2 \\ \vdots \\ h^1_n \end{bmatrix}
=
\begin{bmatrix}
w^1_{11} & w^1_{12} & \cdots & w^1_{1m} \\
w^1_{21} & w^1_{22} & \cdots & w^1_{2m} \\
\vdots & \vdots & \ddots & \vdots \\
w^1_{n1} & w^1_{n2} & \cdots & w^1_{nm}
\end{bmatrix}
\begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_m \end{bmatrix}
$$

  - Slaytta $\mathbf{h} = \mathbf{W}^\top\mathbf{x}$ yazıyor (yani $\mathbf{W} \in \mathbb{R}^{m \times n}$ convention'ı); yukarıdaki satır-başına-nöron yazımı ise $\mathbf{h} = \mathbf{W}\mathbf{x}$, $\mathbf{W} \in \mathbb{R}^{n \times m}$. İkisi aynı şey, sadece $\mathbf{W}$'nin hangi yönde saklandığı farklı. Activation sadelik için gösterilmedi.
- Hidden layer sayısına göre (output layer hariç) ilgili ağırlıklar:

| Hidden layer | Hesap |
|---|---|
| 0 (perceptron) | $h = \sigma(\mathbf{w}^\top\mathbf{x})$ |
| 1 | $\mathbf{h} = \boldsymbol{\sigma}(\mathbf{W}^\top\mathbf{x})$ |
| 2 | $\mathbf{h} = \boldsymbol{\sigma}(\mathbf{W}_2^\top\boldsymbol{\sigma}(\mathbf{W}_1^\top\mathbf{x}))$ |
| 3 | $\mathbf{h} = \boldsymbol{\sigma}(\mathbf{W}_3^\top\boldsymbol{\sigma}(\mathbf{W}_2^\top\boldsymbol{\sigma}(\mathbf{W}_1^\top\mathbf{x})))$ |
| $N$ | $\mathbf{h} = \boldsymbol{\sigma}(\mathbf{W}_N^\top \cdots \boldsymbol{\sigma}(\mathbf{W}_1^\top\mathbf{x}) \cdots)$ |

- Her hidden layer = bir matris daha.
- $\boldsymbol{\sigma}$, $\sigma$'nın element-wise uygulanan multivariate versiyonu:

$$
\boldsymbol{\sigma}: \mathbb{R}^n \to \mathbb{R}^n, \qquad \boldsymbol{\sigma}(\mathbf{x}) = [\sigma(x_1), \dots, \sigma(x_n)]^\top
$$

- **Kritik nokta:** non-linear activation olmasaydı $n$ matrisi tek bir matrise çökertebilirdin:

$$
\mathbf{W}_N^\top \cdots \mathbf{W}_2^\top \mathbf{W}_1^\top \mathbf{x} = (\mathbf{W}_1\mathbf{W}_2\cdots\mathbf{W}_N)^\top \mathbf{x} = \mathbf{W}^\top_{\text{tek}}\,\mathbf{x}
$$

  Non-linear activation yerindeyken artık birden çok layer'ı tek layer'a indirmek mümkün değil.

#### Hidden layer sayısının etkisi

| Hidden layer | Decision boundary |
|---|---|
| 0 (perceptron) | Data space'te sadece **lineer** sınır çizebilir |
| 1 | Lineer sınırları **birleştirebilir** (konveks bölgeler, ör. XOR şeridi) |
| 2+ | **Keyfi karmaşıklıkta** sınırlar üretebilir |

- Daha çok layer → daha çok representation power → daha çok ağırlık → eğitmek için daha çok veri ve hesaplama gücü.
- (Not: "1 hidden layer sadece konveks bölge" tablosu klasik sezgidir — tek hidden layer'lı ve **threshold** nöronlu network'ler için; aşağıdaki universality teoremine göre yeterince genişse 1 hidden layer da her sınırı yaklaşık temsil edebilir.)

#### Universality

- MLP'lerin **tek bir hidden layer** ile bile **universal approximator** olduğu kanıtlandı: yeterince hidden nöronla, kompakt bir küme üzerindeki herhangi bir sürekli fonksiyonu istenen hassasiyetle yaklaşık olarak temsil edebilir (Cybenko, 1989 sigmoid için; Hornik, 1991 genel).
- Yani (teoride) her fonksiyonu öğrenebilir. O zaman neden daha derin network'ler?
  - Çünkü derin network'ler bazı fonksiyonları **çok daha kompakt** temsil eder. Daha dar ama derin bir network'ün performansını yakalamak için **aşırı geniş** bir shallow network (çok sayıda hidden nöron) gerekebilir.
  - Daha az parametre → daha az veri ihtiyacı.
  - Dikkat: teorem "böyle ağırlıklar **var**" der; onları gradient descent ile **bulabileceğimizi** veya genelleyeceğini söylemez.
- Bunu şöyle düşün: tek hidden layer, her şeyi tek seferde ezberleyen bir sözlük gibi; derin network ise kavramları üst üste inşa eder (kenar → şekil → nesne). Aynı bilgiyi çok daha az "sayfa"yla anlatır.

### 4.3 Activation function — MLP'nin anahtar bileşeni

$$
o = \sigma\Big(\sum_{i=0}^{n} w_i x_i\Big)
$$

- Her nöronun output'unun sabit bir aralıkta ($[-1, +1]$ vb.) kalmasını sağlar (her activation için değil; ReLU üstten sınırsız).
- Birden çok hidden layer'ın tek layer'a çökmesini engeller; böylece lineer ayrılamayan veriyi ayırma kapasitesini kaybetmeyiz.
- **Neden non-linear?** Aksi halde birden çok lineer layer olsa bile toplam hesap yine lineer, lineer ayrılamayan dataset'lerle baş edemez.
- Ama **herhangi** bir non-linear fonksiyonu kullanamayız. Gradient descent ile kullanacaksak (en azından parça parça), (kolayca) türevlenebilir ve **güvenilir şekilde sıfır olmayan türevler** üreten bir şey lazım.

#### XOR artık çözüldü

![XOR için 2-2-1 MLP: node 1 = OR, node 2 = NAND, node 3 = AND; iki boundary arası gri şerit pozitif sınıf](../../../DL/fig/l04_p015_1.png)

- Ağırlıklar $[w_1, w_2, b]$:
  - Node 1: $[1, 1, -0.5]^\top$ → $x_1 + x_2 - 0.5 > 0$ → **OR**
  - Node 2: $[-1, -1, 1.5]^\top$ → $-x_1 - x_2 + 1.5 > 0$ → **NAND**
  - Node 3: $[1, 1, -1.5]^\top$ (input'u node 1 ve 2'nin output'ları) → **AND**
- Kontrol (step activation):

| $x_1$ | $x_2$ | Node 1 (OR) | Node 2 (NAND) | Node 3 (AND) = XOR |
|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 0 |
| 0 | 1 | 1 | 1 | 1 |
| 1 | 0 | 1 | 1 | 1 |
| 1 | 1 | 1 | 0 | 0 |

- Geometrik olarak: boundary 1 ve boundary 2 iki paralel doğru; aradaki şerit "+", dışı "−". Lineer ayrılmazlık artık sorun değil.

#### Sigmoid / logistic

$$
\sigma(x) = \frac{1}{1 + e^{-x}}, \qquad \sigma'(x) = \sigma(x)\big(1 - \sigma(x)\big)
$$

- Türevin türetilmesi:

$$
\sigma'(x) = \frac{e^{-x}}{(1+e^{-x})^2}
= \frac{1}{1+e^{-x}} \cdot \frac{(1 + e^{-x}) - 1}{1+e^{-x}}
= \sigma(x)\big(1-\sigma(x)\big)
$$

- \+ Türevlenebilir, smooth gradient, input'u $[0, 1]$'e sıkıştırır. Tarihsel olarak popüler.
- − **Saturated** nöronlar gradient'i "öldürür" (sıfıra çeker): $|x|$ büyükken $\sigma'(x) \approx 0$. Maksimum türev bile sadece $\sigma'(0) = 1/4$.
- − Exponential hesaplama olarak pahalı.
- − **Zero-centered değil**, merkezi $0.5$. Neden sorun? ↓

#### Zero-centered olmayan activation'ların sorunu

- Sigmoid output'u $[0,1]$'de olduğundan önceki layer'ın output'u, yani sonraki layer'a gelen input, element-wise hep pozitif: $f = \mathbf{w}^\top\mathbf{x} + b$'de $\mathbf{x} > 0$.
- Chain rule:

$$
\frac{df}{dw_i} = x_i, \qquad \frac{dL}{dw_i} = \frac{dL}{df}\frac{df}{dw_i} = \frac{dL}{df}\, x_i
$$

- $x_i > 0$ olduğundan $\dfrac{dL}{dw_i}$'nin işareti **tüm $i$ için** $\dfrac{dL}{df}$'nin işaretiyle aynı. Yani gradient descent sırasında güncelleme ya **tüm** $\mathbf{w}$ boyutlarında pozitif ya da **tüm** boyutlarda negatif (kısıtlı hareket seçenekleri).
- 2D'de sadece 1. ve 3. çeyrek yönlerinde adım atılabilir; optimum 4. çeyrek yönündeyse **zikzak** çizerek gidilir:

![Zero-centered olmayan input'larla izin verilen gradient yönleri (yeşil çeyrekler) ve optimal w'ye zikzak ilerleme](../../../DL/fig/l04_p017_1.png)

- Bu durum **batch**'ler kullanılarak kısmen hafifler (batch içindeki örneklerin $dL/df$ işaretleri farklı olabilir, toplam gradient karışık işaretli olur).

#### Tanh (hyperbolic tangent)

$$
\tanh(x) = \frac{e^x - e^{-x}}{e^x + e^{-x}} = 2\sigma(2x) - 1, \qquad \tanh'(x) = 1 - \tanh^2(x)
$$

- \+ Output **zero-centered** $[-1, +1]$: output'ları kolayca "güçlü negatif / nötr / güçlü pozitif" diye yorumlayabiliriz.
- − Saturated olunca yine gradient'i öldürür.

#### ReLU (Rectified Linear Unit)

$$
\text{ReLU}(x) = \max(0, x), \qquad \text{ReLU}'(x) = \begin{cases} 1, & x > 0 \\ 0, & x < 0 \end{cases}
$$

- \+ Hesaplama olarak verimli (exponential yok).
- \+ $x > 0$ bölgesinde saturate olmaz.
- \+ Non-saturating özelliği sayesinde convergence'ı hızlandırır (AlexNet makalesinde CIFAR-10'da %25 training error'a tanh'tan ~6 kat hızlı ulaşıldı).
- − Zero-centered değil.
- − Negatif tarafta gradient sıfır (plateau). BP sırasında bazı nöronların ağırlık ve bias'ları güncellenmez. Bu, hiç aktive olmayan **dead neuron**'lar yaratabilir.
- ($x=0$'da türevsiz; pratikte $0$ alınır.)

#### Leaky ReLU

$$
\text{LeakyReLU}(x) = \max(\alpha x, x), \qquad \alpha \text{ küçük, ör. } 0.01
$$

- \+ Saturate olmaz, hesaplama verimli, hızlı convergence.
- \+ Negatif input'lar için bu küçük değişiklik sayesinde grafiğin sol tarafında gradient sıfır değil; o bölgede artık dead neuron yok.

#### Parametric ReLU (PReLU)

$$
\text{PReLU}(x) = \begin{cases} x, & x \ge 0 \\ a x, & x < 0 \end{cases}, \qquad a \text{ öğrenilen parametre}
$$

- O da dead neuron sorununu çözmeyi hedefler; negatif kısmın eğimini **öğrenilebilir** bir argüman $a$ olarak verir (He et al., 2015).
- Leaky ReLU dead neuron sorununu hâlâ çözemediğinde ve ilgili bilgi sonraki layer'a başarıyla aktarılamadığında kullanılır.

#### ELU (Exponential Linear Unit)

$$
\text{ELU}(x) = \begin{cases} x, & x > 0 \\ \alpha\,(e^{x} - 1), & x \le 0 \end{cases}
$$

- Leaky ReLU ve PReLU'nun düz çizgisinin aksine negatif değerler için **exponential** bir eğri kullanır (slaytta "log curve" deniyor; doğrusu exponential).
- Output'u $-\alpha$'ya eşit olana kadar yavaşça yumuşar; ReLU ise 0'da keskin döner.
- Negatif input'lar için bu eğri sayesinde dead ReLU sorununu önler.
- − Exponential yüzünden hesaplama maliyeti artar.
- − $\alpha$ öğrenilmez (hyperparameter).

#### Swish (SiLU)

$$
\text{Swish}(x) = x \cdot \sigma(\beta x) \qquad (\beta = 1 \text{ ise SiLU})
$$

- Smooth bir fonksiyon: $x = 0$ civarında ReLU gibi aniden yön değiştirmez; 0'dan küçük değerlere doğru yumuşakça eğilir, sonra tekrar yukarı çıkar.
- ReLU küçük negatif değerleri sıfırlıyordu; ama bu negatif değerler verideki pattern'leri yakalamak için hâlâ anlamlı olabilir.
- **Non-monotonic** olması input verisinin ifadesini zenginleştirir (Ramachandran et al., 2017).

#### GELU (Gaussian Error Linear Unit)

$$
\text{GELU}(x) = x\,P(X \le x) = x\,\Phi(x)
\approx 0.5\,x\left(1 + \tanh\!\left[\sqrt{2/\pi}\,\big(x + 0.044715\,x^3\big)\right]\right)
$$

- $\Phi$: standart normal dağılımın CDF'i. Sezgi: input'u, "bir standart normal değişkenden büyük olma olasılığı" ile ağırlıklandır; deterministik ReLU yerine olasılıksal bir kapı.
- Non-linearity'si ReLU ve ELU'dan iyi; computer vision, NLP ve speech recognition'da performans artışı raporlanmış (Hendrycks & Gimpel, 2016). **Transformer'larda yaygın** (BERT, GPT).

#### Softplus

$$
\text{Softplus}(x) = \log(1 + e^{x}), \qquad \text{Softplus}'(x) = \sigma(x)
$$

- ReLU'nun smooth versiyonu; output hep pozitif (ör. bir varyans parametresini tahmin ederken kullanışlı).

#### Karşılaştırma

![CIFAR-10 doğruluğu: ResNet, Wide ResNet, DenseNet üzerinde ReLU, Leaky ReLU, PReLU, Softplus, ELU, SELU, GELU, Swish (Ramachandran et al.)](../../../DL/fig/l04_p025_1.png)

- Farklar genelde %1 civarında; mimariden mimariye kazanan değişiyor.

| Activation | Aralık | Zero-centered | Saturate? | Dead neuron? | Maliyet |
|---|---|---|---|---|---|
| Sigmoid | $(0,1)$ | Hayır | İki tarafta | — | exp |
| Tanh | $(-1,1)$ | Evet | İki tarafta | — | exp |
| ReLU | $[0,\infty)$ | Hayır | Sadece $x<0$ (gradient 0) | Evet | çok ucuz |
| Leaky ReLU / PReLU | $(-\infty,\infty)$ | Yaklaşık | Hayır | Hayır | ucuz |
| ELU | $(-\alpha,\infty)$ | Yaklaşık | $x \to -\infty$ | Hayır | exp |
| Swish / GELU | $\approx[-0.28,\infty)$ / $\approx[-0.17,\infty)$ | Yaklaşık | $x \to -\infty$ | Hayır | exp / erf |

- **Özet (hocanın tavsiyesi):**
  - Kafana takma: ReLU ya da varyantlarından birini kullan.
  - Sigmoid ve tanh'tan (hidden layer'larda) kaçın.
  - Performansın son %1'ini sıkmak istiyorsan diğer seçeneklerle deney yap.

```python
#################################################
# nn.ReLU
# ^^^^^^^^^^^^^^^^^^^^^^
# Non-linear activations are what create the complex mappings between the model's inputs and outputs.
# They are applied after linear transformations to introduce *nonlinearity*, helping neural networks
# learn a wide variety of phenomena.
#
# In this model, we use `nn.ReLU <https://pytorch.org/docs/stable/generated/torch.nn.ReLU.html>`_ between our
# linear layers, but there's other activations to introduce non-linearity in your model.

print(f"Before ReLU: {hidden1}\n\n")
hidden1 = nn.ReLU()(hidden1)
print(f"After ReLU: {hidden1}")
```

> Kaynak: [Build the Neural Network — PyTorch Tutorials](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html) — pytorch/tutorials, [beginner_source/basics/buildmodel_tutorial.py#L126-L138](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/basics/buildmodel_tutorial.py#L126-L138)

- Diğerleri aynı arayüzle: `nn.Sigmoid()`, `nn.Tanh()`, `nn.LeakyReLU(0.01)`, `nn.PReLU()`, `nn.ELU(alpha=1.0)`, `nn.SiLU()` (= Swish), `nn.GELU()` (`approximate="tanh"` ile yukarıdaki tanh yaklaşımı), `nn.Softplus()`.

### 4.4 Error'dan loss'a

- Perceptron'un basit binary error fonksiyonu MLP için artık yeterli değil:

$$
E(\mathbf{w}) = -\sum_{i \in \mathcal{M}} \mathbf{w}^\top\mathbf{x}^{(i)} y^{(i)}
$$

- MLP temelde (universal) **parametrik bir function approximator**; bir örneğin "doğru" ya da "yanlış" sınıflandığını binary şekilde söylemek yetmez. Ne kadar yanlış olduğunu ölçmek lazım.
- **Perceptron: error function → MLP: cost ya da loss function.**
- $I$ adet input-output çiftinden oluşan training dataset'i $\{(\mathbf{x}_i, \mathbf{y}_i)\}_{i=1}^I$ verildiğinde, loss function'ın işi modelin **ne kadar kötü** olduğunu ölçmek:

$$
L\big[\{\mathbf{x}_i, \mathbf{y}_i\}, \mathbf{f}[\mathbf{x}, \boldsymbol{\phi}]\big] \quad \text{ya da kısaca} \quad L[\boldsymbol{\phi}]
$$

  - Model input'ları output'lara daha iyi eşledikçe **daha küçük** olan bir scalar döner.
  - Optimization sırasında: $L$'yi minimize eden parametreleri bul, $\hat{\boldsymbol{\phi}} = \arg\min_{\boldsymbol{\phi}} L[\boldsymbol{\phi}]$.

#### Model bir olasılık dağılımı tahmin eder

- Eski bakış: model input $\mathbf{x}$ verildiğinde output $y$'yi tahmin eder ($x \to y$).
- Yeni bakış: model, input $\mathbf{x}$ verildiğinde output'lar üzerinde bir **koşullu olasılık dağılımı** $Pr(\mathbf{y} \mid \mathbf{x})$ tahmin eder.

| Görev | Örnek output | Dağılım |
|---|---|---|
| Regression | $[-1.9]$ (dağılımın ortalaması) | Normal |
| Binary classification | $[0.1, 0.9]$ (portakal, elma) | Bernoulli |
| Multi-class classification | $[0.1, 0.3, 0.5, 0.05, 0.05]$ (cat, dog, ..., bird) | Categorical |

- Model bir olasılık dağılımını nasıl tahmin eder?
  1. Output $\mathbf{y}$'yi parametreler $\boldsymbol{\theta}$ cinsinden modellemek için bilinen bir dağılım seç (normal, Bernoulli...).
  2. Training data'ya en iyi uyan dağılımı öğrenmek için ANN kullan. Nasıl? Her zamanki gibi **MLE** ile!
  - Örnek: "Elma mı portakal mı?" Verilen $\mathbf{x}$ için $[0.0, 1.0]$'a olabildiğince yakın bir output verecek Bernoulli parametresi $\lambda$'yı öğren.
- Gerçek objective'i (accuracy, precision vb.) optimize etmek yerine bir **surrogate loss** benimsiyoruz. Accuracy türevlenemez (parçalı sabit); NLL türevlenebilir. Bu, saf optimization ile ML arasındaki farklardan biri.

#### Maximum Likelihood Estimation (MLE)

- MLE, verilen bir model için gözlenen veriyi **en iyi açıklayan** parametre kümesini bulur.
- Semboller:
  - $\mathbf{f}$: ANN'in, $\boldsymbol{\phi}$: ANN'in parametre vektörü, $\mathbf{x}$: ANN'in input'u
  - $\mathbf{y}$: ideal olasılık dağılımı olarak output
  - $\boldsymbol{\theta}$: $\mathbf{y}$'yi modelleyen, bizim seçtiğimiz bilinen dağılımın parametre vektörü; $\boldsymbol{\theta} = \mathbf{f}[\mathbf{x}, \boldsymbol{\phi}]$
- Training verisini en iyi açıklayan olasılık dağılımlarını üreten network parametreleri $\hat{\boldsymbol{\phi}}$'yi bulmak istiyoruz (örnekler i.i.d. varsayımıyla):

$$
\hat{\boldsymbol{\phi}}
= \arg\max_{\boldsymbol{\phi}} \left[\prod_{i=1}^{I} Pr\big(\mathbf{y}_i \mid \mathbf{f}[\mathbf{x}_i, \boldsymbol{\phi}]\big)\right]
= \arg\max_{\boldsymbol{\phi}} \left[\sum_{i=1}^{I} \log Pr\big(\mathbf{y}_i \mid \mathbf{f}[\mathbf{x}_i, \boldsymbol{\phi}]\big)\right]
$$

- Neden log?
  - Çarpımı maksimize etmek pratik değil: terimler küçük olabilir, $I$ tane olasılığın çarpımı float'ta **underflow** olur.
  - Log **monotonic** artan bir fonksiyon, bu yüzden argmax'ın yeri değişmez.
  - Çarpımı toplama çevirir; artık terimlerin küçük olması önemli değil, sayısal kararsızlık yok. Türevini almak da kolay.
  - (Slaytta "log convex landscape'ler yaratma eğiliminde" deniyor; bu üstel aile dağılımlarının parametreleri için doğru, ama derin bir network'ün parametreleri $\boldsymbol{\phi}$ açısından NLL genelde **non-convex**.)
- Konvansiyon gereği loss'lar hep **minimize** edilir, bu yüzden işareti çevirip minimum alıyoruz: **negative log-likelihood (NLL)**

$$
\hat{\boldsymbol{\phi}}
= \arg\min_{\boldsymbol{\phi}} \left[-\sum_{i=1}^{I} \log Pr\big(\mathbf{y}_i \mid \mathbf{f}[\mathbf{x}_i, \boldsymbol{\phi}]\big)\right]
= \arg\min_{\boldsymbol{\phi}} \big[L[\boldsymbol{\phi}]\big]
$$

#### Inference'ta

- Minimizasyon bitti, output olarak bir olasılık dağılımı var. Bununla ne yapacağız? Dağılım değil, gerçek bir tahmin istiyoruz. Basit: **maksimumunu** alırız.
- $[0.1, 0.3, 0.5, 0.05, 0.05]$ → 3. sınıf (olasılığı 0.5).

#### Loss function kurma tarifi

1. Tahminlerin domain'i üzerinde tanımlı, parametreleri $\boldsymbol{\theta}$ olan uygun bir olasılık dağılımı $Pr(\mathbf{y} \mid \boldsymbol{\theta})$ seç.
2. ML modeli $\mathbf{f}[\mathbf{x}, \boldsymbol{\phi}]$'yi bu parametrelerden birini ya da birkaçını tahmin edecek şekilde kur: $\boldsymbol{\theta} = \mathbf{f}[\mathbf{x}, \boldsymbol{\phi}]$ ve $Pr(\mathbf{y} \mid \boldsymbol{\theta}) = Pr(\mathbf{y} \mid \mathbf{f}[\mathbf{x}, \boldsymbol{\phi}])$.
3. Modeli eğitmek için, training çiftleri $\{\mathbf{x}_i, \mathbf{y}_i\}$ üzerinde NLL loss'u minimize eden $\hat{\boldsymbol{\phi}}$'yi bul.
4. Yeni bir test örneği $\mathbf{x}$ için inference: ya tam dağılım $Pr(\mathbf{y} \mid \mathbf{f}[\mathbf{x}, \hat{\boldsymbol{\phi}}])$'yi ya da bu dağılımın maksimumunu döndür.

- Bunu şöyle düşün: tarif bir kalıp; "hangi dağılım?" sorusuna verdiğin cevap hangi loss'u kullanacağını otomatik belirliyor. Normal → MSE, Bernoulli → binary CE, Categorical → CE.

#### Univariate regression → MSE

1. **Dağılım:** scalar output $y \in \mathbb{R}$ için mantıklı seçim **normal dağılım**:

$$
Pr(y \mid \mu, \sigma^2) = \frac{1}{\sqrt{2\pi\sigma^2}} \exp\left[-\frac{(y-\mu)^2}{2\sigma^2}\right]
$$

2. **Model** ortalamayı tahmin etsin: $\mu = f[\mathbf{x}, \boldsymbol{\phi}]$:

$$
Pr(y \mid f[\mathbf{x}, \boldsymbol{\phi}], \sigma^2) = \frac{1}{\sqrt{2\pi\sigma^2}} \exp\left[-\frac{(y - f[\mathbf{x}, \boldsymbol{\phi}])^2}{2\sigma^2}\right]
$$

3. **Loss** (NLL) ve adım adım sadeleştirme:

$$
\begin{aligned}
\hat{\boldsymbol{\phi}}
&= \arg\min_{\boldsymbol{\phi}} \left[-\sum_{i=1}^{I} \log\left[\frac{1}{\sqrt{2\pi\sigma^2}} \exp\left[-\frac{(y_i - f[\mathbf{x}_i, \boldsymbol{\phi}])^2}{2\sigma^2}\right]\right]\right] \\
&= \arg\min_{\boldsymbol{\phi}} \left[-\sum_{i=1}^{I} \left(\log\left[\frac{1}{\sqrt{2\pi\sigma^2}}\right] - \frac{(y_i - f[\mathbf{x}_i, \boldsymbol{\phi}])^2}{2\sigma^2}\right)\right] \\
&= \arg\min_{\boldsymbol{\phi}} \left[-\sum_{i=1}^{I} -\frac{(y_i - f[\mathbf{x}_i, \boldsymbol{\phi}])^2}{2\sigma^2}\right] \\
&= \arg\min_{\boldsymbol{\phi}} \left[\sum_{i=1}^{I} \big(y_i - f[\mathbf{x}_i, \boldsymbol{\phi}]\big)^2\right]
\end{aligned}
$$

  - 2. satır: $\log(ab) = \log a + \log b$ ve $\log(\exp(z)) = z$.
  - 3. satır: $\log[1/\sqrt{2\pi\sigma^2}]$ $\boldsymbol{\phi}$'ye bağlı değil → argmin'i etkilemez, atılır.
  - 4. satır: pozitif sabit $1/(2\sigma^2)$ argmin'i etkilemez; iki eksi birbirini götürür.
- **Sonuç: normal dağılım varsayımıyla NLL minimize etmek = least squares minimize etmek!** MSE'nin "neden kare?" sorusunun cevabı bu.

![Regression'da NLL: her x için modelin ortalamasını tahmin ettiği bir normal dağılım; noktalar bu dağılımlar altında ne kadar olasıysa loss o kadar küçük](../../../DL/fig/l04_p038_1.png)

4. **Inference:** normal dağılımın maksimumu ortalamasıdır, yani doğrudan $f[\mathbf{x}, \hat{\boldsymbol{\phi}}]$.

#### Binary classification → binary cross-entropy

1. **Domain:** $y \in \{0, 1\}$. **Bernoulli dağılımı**, tek parametre $\lambda \in [0, 1]$ ($y=1$ olma olasılığı):

$$
Pr(y \mid \lambda) = \begin{cases} 1 - \lambda, & y = 0 \\ \lambda, & y = 1 \end{cases}
\qquad \Longleftrightarrow \qquad
Pr(y \mid \lambda) = (1-\lambda)^{1-y}\,\lambda^{y}
$$

2. **Problem:** network'ün output'u herhangi bir şey olabilir, ama $\lambda \in [0,1]$ olmalı. **Çözüm:** "her şeyi" $[0,1]$'e eşleyen bir fonksiyondan geçir: **sigmoid**!

$$
\lambda = \text{sig}\big[f[\mathbf{x}, \boldsymbol{\phi}]\big],
\qquad
Pr(y \mid \mathbf{x}) = \big(1 - \text{sig}[f[\mathbf{x}, \boldsymbol{\phi}]]\big)^{1-y}\, \text{sig}[f[\mathbf{x}, \boldsymbol{\phi}]]^{y}
$$

![(a) Network output'u f[x,φ] keyfi değer alır, (b) sigmoid'den geçer, (c) sonuç λ = Pr(y=1|x) ve 1−λ](../../../DL/fig/l04_p042_1.png)

3. **Loss** (NLL), log'u alınca üstler çarpan olur:

$$
L[\boldsymbol{\phi}] = \sum_{i=1}^{I} -(1 - y_i)\log\big[1 - \text{sig}[f[\mathbf{x}_i, \boldsymbol{\phi}]]\big] - y_i \log\big[\text{sig}[f[\mathbf{x}_i, \boldsymbol{\phi}]]\big]
$$

  - Buna **binary cross-entropy loss** denir. İlk terim sadece $y_i = 0$ iken, ikinci terim sadece $y_i = 1$ iken hesaplanır.
4. **Inference:** $\lambda > 0.5$ ise $y = 1$, değilse $0$ seç.

#### Multi-class classification → (categorical) cross-entropy

1. **Domain:** $y \in \{1, 2, \dots, K\}$. **Categorical dağılım**, $K$ parametre $\lambda_k \in [0, 1]$, toplamları 1:

$$
Pr(y = k) = \lambda_k, \qquad \sum_{k=1}^{K} \lambda_k = 1
$$

2. **Problem:** network output'u herhangi bir şey olabilir; parametreler $[0,1]$'de olmalı ve toplamları 1 olmalı. **Çözüm:** "her şeyi" toplamı bir olan $[0,1]$ değerlerine eşleyen fonksiyon: **softmax**

$$
\text{softmax}_k[\mathbf{z}] = \frac{\exp[z_k]}{\sum_{k'=1}^{K} \exp[z_{k'}]},
\qquad
Pr(y = k \mid \mathbf{x}) = \text{softmax}_k\big[\mathbf{f}[\mathbf{x}, \boldsymbol{\phi}]\big]
$$

  - exp her şeyi pozitif yapar, payda normalize eder.

![(a) Network'ün K=3 output'u (logit'ler) f1, f2, f3; (b) softmax sonrası λ1, λ2, λ3 her x için toplamı 1 olan olasılıklar](../../../DL/fig/l04_p047_1.png)

3. **Loss** (NLL):

$$
L[\boldsymbol{\phi}] = -\sum_{i=1}^{I} \log\Big[\text{softmax}_{y_i}\big[\mathbf{f}[\mathbf{x}_i, \boldsymbol{\phi}]\big]\Big]
= -\sum_{i=1}^{I} \left( f_{y_i}[\mathbf{x}_i, \boldsymbol{\phi}] - \log\sum_{k'=1}^{K}\exp\big[f_{k'}[\mathbf{x}_i, \boldsymbol{\phi}]\big] \right)
$$

  - Buna **(multiclass ya da categorical) cross-entropy loss** denir.
  - Cross-entropy iki dağılım arasındaki farkı ölçen genel amaçlı bir ölçü; KL divergence ile yakından ilişkili: $H(p, q) = H(p) + D_{KL}(p \,\|\, q)$. One-hot hedef $p$ için $H(p) = 0$, yani CE = KL. (CE kendisi tam anlamıyla bir divergence değil: $p = q$ iken sıfır olmaz, $H(p)$ olur.)
  - Loss function olarak kullanıldığında CE ve NLL aynı şekilde hesaplanır: **"CE" == "NLL" == "log loss"**.
4. **Inference:** en büyük olasılıklı sınıfı seç, $\hat{y} = \arg\max_k \lambda_k$.

#### Türetme: softmax + CE'nin gradient'i

- Tek örnek, logit'ler $\mathbf{z}$, olasılıklar $p_k = \text{softmax}_k(\mathbf{z})$, one-hot hedef $\mathbf{t}$ ($t_y = 1$):

$$
L = -\log p_y = -z_y + \log\sum_{k'} e^{z_{k'}}
\quad\Rightarrow\quad
\frac{\partial L}{\partial z_k} = -t_k + \frac{e^{z_k}}{\sum_{k'} e^{z_{k'}}} = p_k - t_k
$$

- Aynı şekilde sigmoid + binary CE için $\dfrac{\partial L}{\partial z} = \lambda - y$. Gradient = "tahmin − hedef"; ne kadar yanlışsan o kadar büyük. Bu yüzden output'ta sigmoid/softmax ile CE birlikte kullanılır: sigmoid'in saturate olmasından gelen küçük türev CE'nin $1/\lambda$ terimiyle sadeleşir.

#### Örnek: el yazısı rakam tanıma

- Klasik örnek: 28×28 piksellik bir rakam görüntüsü → 784 input → hidden layer(lar) → 10 output. En büyük değeri veren output birimi (sınıf) kazanır.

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

> Kaynak: [Build the Neural Network — PyTorch Tutorials](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html) — pytorch/tutorials, [beginner_source/basics/buildmodel_tutorial.py#L48-L63](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/basics/buildmodel_tutorial.py#L48-L63)

```python
X = torch.rand(1, 28, 28, device=device)
logits = model(X)
pred_probab = nn.Softmax(dim=1)(logits)
y_pred = pred_probab.argmax(1)
print(f"Predicted class: {y_pred}")
```

> Kaynak: [Build the Neural Network — PyTorch Tutorials](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html) — pytorch/tutorials, [beginner_source/basics/buildmodel_tutorial.py#L81-L85](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/basics/buildmodel_tutorial.py#L81-L85)

- Model **logit** döndürüyor, softmax yok. Çünkü PyTorch'ta `nn.CrossEntropyLoss` softmax'i (log-softmax olarak, sayısal kararlı biçimde) **kendi içinde** yapıyor:

```python
>>> # Example of target with class indices
>>> loss = nn.CrossEntropyLoss()
>>> input = torch.randn(3, 5, requires_grad=True)
>>> target = torch.empty(3, dtype=torch.long).random_(5)
>>> output = loss(input, target)
>>> output.backward()
```

> Kaynak: [torch.nn.CrossEntropyLoss — PyTorch docs](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html) — pytorch/pytorch, [torch/nn/modules/loss.py#L1322-L1327](https://github.com/pytorch/pytorch/blob/9735b7ff1165f4c73ffcb22b526645e27a8bf44e/torch/nn/modules/loss.py#L1322-L1327)

- Binary için sigmoid + BCE'yi tek adımda, sayısal kararlı yapan `nn.BCEWithLogitsLoss`:

```python
>>> loss = nn.BCEWithLogitsLoss()
>>> input = torch.randn(3, requires_grad=True)
>>> target = torch.empty(3).random_(2)
>>> output = loss(input, target)
>>> output.backward()
```

> Kaynak: [torch.nn.BCEWithLogitsLoss — PyTorch docs](https://docs.pytorch.org/docs/stable/generated/torch.nn.BCEWithLogitsLoss.html) — pytorch/pytorch, [torch/nn/modules/loss.py#L815-L819](https://github.com/pytorch/pytorch/blob/9735b7ff1165f4c73ffcb22b526645e27a8bf44e/torch/nn/modules/loss.py#L815-L819)

- Regression için `nn.MSELoss()` (Gaussian NLL'in sabitleri atılmış hâli).

| Görev | Output node | Output activation | Loss | PyTorch |
|---|---|---|---|---|
| Regression | 1 | yok (identity) | MSE | `nn.MSELoss` |
| Binary | 1 | sigmoid | binary CE | `nn.BCEWithLogitsLoss` |
| Binary (alternatif) | 2 | softmax | categorical CE | `nn.CrossEntropyLoss` |
| Multi-class ($K$) | $K$ | softmax | CE | `nn.CrossEntropyLoss` |

### 4.5 Network topology'sine karar vermek

- **Input sayısı?** Feature sayısı.
- **Output node sayısı?** Yukarıdaki tablo: regression için tek node; 2 sınıf için ya sigmoid'li tek node + binary CE ya da softmax'lı 2 node + CCE; $K$ sınıf için softmax'lı $K$ node + CE.
- **Hidden node sayısı?**
  - Daha çok layer ve daha çok hidden node → daha yüksek representation power, ama eğitmesi daha zor: daha çok veri, daha çok hesaplama gücü ister ve overfit etmeye meyillidir.
  - Network topology tasarımı çoğunlukla **empirik** (ML'in %90'ı gibi).
- Layer başına daha çok nöron → karmaşık decision boundary'ler için daha yüksek kapasite. Ama aynı zamanda training verisine **özgü**, genelleme kapasitesi zayıf sınırlar (kaya ile sert yer arasında kalmak):

![Aynı veri: 3, 6 ve 20 hidden nöronlu network'lerin decision boundary'leri; 20 nöronda sınır her gürültülü noktaya bükülüyor](../../../DL/fig/l04_p052_1.png)

### 4.6 Regularization'ın önemi

- Bu yüzden network ağırlıklarını regularize etmek için uzun bir hile listesi kullanırız: ağırlıkların tutarlı şekilde küçük değerlerde kalmasını (ne çok küçük ne çok büyük) sağlayıp kararlı bir öğrenme performansı ve güvenilir bir output elde etmek için.
- Modelin karmaşıklığını cezalandıran ek bir loss terimi kullanmak yaygın:

$$
L_{\text{total}} = L_{\text{original}} + \lambda\, R(\mathbf{W})
$$

  - $\lambda$: **regularization parametresi**, empirik olarak ayarlanır.

| Regularizer | $R(\mathbf{W})$ | Etkisi |
|---|---|---|
| L2 (ridge) | $\sum_k\sum_l W_{k,l}^2$ | Büyük ağırlıkları cezalandırır, hepsini küçültür (**weight decay**) |
| L1 (lasso) | $\sum_k\sum_l \lvert W_{k,l}\rvert$ | Ağırlıkları tam sıfıra iter (sparsity) |
| L1 + L2 (elastic net) | $\sum_k\sum_l \beta W_{k,l}^2 + \lvert W_{k,l}\rvert$ | İkisinin karışımı |

- Neden L2'ye **weight decay** denir? GD adımına bak:

$$
\mathbf{W} \leftarrow \mathbf{W} - \eta\big(\nabla L_{\text{original}} + 2\lambda\mathbf{W}\big) = (1 - 2\eta\lambda)\,\mathbf{W} - \eta\nabla L_{\text{original}}
$$

  Her adımda ağırlıklar $(1 - 2\eta\lambda)$ çarpanıyla "çürür". PyTorch'ta optimizer'ın `weight_decay` argümanı bunu yapar (ör. `torch.optim.SGD(model.parameters(), lr=1e-2, weight_decay=1e-4)`); Adam için ayrıştırılmış versiyonu AdamW.
- **Network'ün boyutunu regularizer olarak (kapasiteyi kontrol etmek için) kullanma.** Onun yerine büyük network + güçlü regularization ile ağırlıkları küçük tut:

![20 hidden nöronlu aynı network, L2 gücü λ = 0.001, 0.01, 0.1: λ arttıkça sınır yumuşuyor](../../../DL/fig/l04_p054_1.png)

#### Dropout

- Her forward pass'te bazı nöronları rastgele (belli bir olasılıkla) sıfıra ayarla. Seçilme olasılığı bir hyperparameter; genelde **0.5**. Tabii ki sadece **training**'de.
- **Test zamanında** tüm output'lar aktif (hiçbir şey düşürülmez); ama beklenen output'u elde etmek için **keep olasılığı** $1-p$ ile ölçeklenir ($p = 0.5$ iken ikisi de 0.5). Neden? Training'de bir nöron ortalama $(1-p)$ oranında açık; test'te hep açık olursa sonraki layer'a giden toplam $1/(1-p)$ kat büyük olur.
- Pratikte (PyTorch dahil) **inverted dropout** kullanılır: ölçekleme training'de $1/(1-p)$ ile yapılır, test'te hiçbir şey yapılmaz.

![Solda tam bağlı network, sağda dropout uygulanmış hâli (çarpı işaretli nöronlar düşürülmüş)](../../../DL/fig/l04_p055_1.png)

- **Yorum 1:** Network'ü **redundant** bir temsil öğrenmeye zorlar; feature'ların **co-adaptation**'ını engeller. "Kedi skoru" için "kulağı var", "kuyruğu var", "tüylü", "pençeleri var", "yaramaz bakış" feature'larından bazıları rastgele kapanınca network tek bir feature'a yaslanamaz.

![Dropout co-adaptation'ı engeller: kedi skoru, rastgele kapatılan feature'lara rağmen kalanlarla hesaplanabilmeli](../../../DL/fig/l04_p056_1.png)

- **Yorum 2:** Dropout, parametreleri **paylaşan** devasa bir model **ensemble**'ını eğitmek gibi. Her binary mask bir model. 4096 birimli bir FC layer'ın $2^{4096} \approx 10^{1233}$ olası mask'ı var! Evrende yalnızca ~$10^{82}$ atom var.
- Dropout convergence için gereken iteration sayısını kabaca **ikiye katlar**.
- Günümüzde derin network'ler fully connected layer'lar yerine **global average pooling** kullandığından dropout'a pek ihtiyaç duymuyor (dropout çoğunlukla FC layer'larda etkiliydi).

```python
>>> m = nn.Dropout(p=0.2)
>>> input = torch.randn(20, 16)
>>> output = m(input)
```

> Kaynak: [torch.nn.Dropout — PyTorch docs](https://docs.pytorch.org/docs/stable/generated/torch.nn.Dropout.html) — pytorch/pytorch, [torch/nn/modules/dropout.py#L35-L73](https://github.com/pytorch/pytorch/blob/9735b7ff1165f4c73ffcb22b526645e27a8bf44e/torch/nn/modules/dropout.py#L35-L73)

- Docstring açıkça söylüyor: "the outputs are scaled by a factor of $\frac{1}{1-p}$ during training. This means that during evaluation the module simply computes an identity function." Bu yüzden `model.train()` / `model.eval()` çağırmak **şart**.

### 4.7 Backpropagation: MLP için gradient descent

- Perceptron, misclassification error'u minimize etmek için ağırlıklarını değiştirerek öğreniyordu. Ana fikir hâlâ aynı:

$$
\mathbf{w}_{\tau+1} = \mathbf{w}_{\tau} - \eta \nabla E(\mathbf{w})
$$

- Fark: artık birden çok layer, birden çok nöron ve her birinin kendi ağırlık kümesi var. Output layer'ın hatasını biliyoruz ve onu hidden layer'ın ağırlıklarını değiştirmek için kullanabiliriz.
  - Ama hidden layer'ın hatası ne?
  - Ve önceki layer(lar)a nasıl yayılacak (propagate)?
- **Back-Propagation (BP)** (Rumelhart, Hinton & Williams, 1986) iki aşamalı bir çözüm önerir:
  1. **Forward phase:** training verisini network'ten ileri doğru geçir.
  2. **Backward phase:** hatayı hesapla ve hatayı **geriye doğru** yay.
- Algoritma temelde **tek büyük bir chain rule** uygulaması.

#### Genel BP (tek hidden layer'lı ANN için)

```text
0) Input, hidden ve output birimli bir feedforward network oluştur
1) Tüm ağırlıkları küçük rastgele sayılarla başlat, bir learning rate seç
2) Termination koşulu sağlanana kadar (ör. error < epsilon):
     her training örneği için:
         her birimin output'unu hesapla       // örneği network'ten ileri yay
         her output biriminin error'unu hesapla // hataları network'ten geri yay
         her hidden birimin error'unu hesapla
         tüm ağırlıkları error'larına göre güncelle
```

- Model nöronlar arasındaki bağlantı/synapse güçlerini, yani ağırlıkları iteratif olarak günceller.

#### Aşama 1: Forward

- Input'u network'e ver, her nöronun output'unu hesapla. Kolay: ilk layer'dan son layer'a kadar skaler çarpımları hesapla ve activation'dan geçir: $o_j = \sigma\big(\sum_{k} w_{kj} o_k\big)$.
- Ölçeklemeye ve **massive parallelization**'a uygun (her $h_i$ bağımsız hesaplanır, layer = matris çarpımı = GPU). Inference hızlı olabilir!

#### Adım adım örnek: forward pass

- (Örnek: Rabindra Lamsal.) Sigmoid activation, 2-2-2 network, loss = $\frac{1}{2}$(target − output)$^2$ toplamı.

![2-2-2 örnek network: i1=0.1, i2=0.5; w1..w8 = 0.1..0.8; b1=0.25, b2=0.35; hedefler 0.05 ve 0.95](../../../DL/fig/l04_p061_1.png)

- Bağlantılar: $w_1: i_1 \to h_1$, $w_2: i_1 \to h_2$, $w_3: i_2 \to h_1$, $w_4: i_2 \to h_2$, $w_5: h_1 \to o_1$, $w_6: h_2 \to o_1$, $w_7: h_1 \to o_2$, $w_8: h_2 \to o_2$.
- $h_1$ için ($[w_1, w_3, b_1] \cdot [i_1, i_2, 1]$, yani $[0.1, 0.3, 0.25]\cdot[0.1, 0.5, 1]^\top$):

$$
sum_{h1} = i_1 w_1 + i_2 w_3 + b_1 = 0.01 + 0.15 + 0.25 = 0.41,
\qquad
out_{h1} = \frac{1}{1+e^{-0.41}} = 0.60108
$$

- $h_2$ için ($[0.2, 0.4, 0.25]\cdot[0.1, 0.5, 1]^\top$):

$$
sum_{h2} = i_1 w_2 + i_2 w_4 + b_1 = 0.47,
\qquad
out_{h2} = \frac{1}{1+e^{-0.47}} = 0.61538
$$

- $o_1$ ve $o_2$ için:

$$
\begin{aligned}
sum_{o1} &= out_{h1} w_5 + out_{h2} w_6 + b_2 = 1.01977, & out_{o1} &= \sigma(1.01977) = 0.73492 \\
sum_{o2} &= out_{h1} w_7 + out_{h2} w_8 + b_2 = 1.26306, & out_{o2} &= \sigma(1.26306) = 0.77955
\end{aligned}
$$

- **Error hesabı:**

$$
E_{total} = \sum \tfrac{1}{2}(target - output)^2,
\quad
E_1 = \tfrac{1}{2}(0.05 - 0.73492)^2 = 0.23456,
\quad
E_2 = \tfrac{1}{2}(0.95 - 0.77955)^2 = 0.01452
$$

  $E_{total} = 0.24908$.
  - $\frac{1}{2}$ çarpanı türevdeki 2'yi götürmek için konmuş; minimumun yerini değiştirmez.

#### Aşama 2: Backward — output layer ağırlıkları

- Her nöronun error terimini hesapla ve geriye yay; ağırlıkları buna göre güncelle. GD güncelleme formülü:

$$
w_{ij} \leftarrow w_{ij} - \eta \frac{\partial E(\mathbf{x})}{\partial w_{ij}}
$$

  ($w_{ij}$: $o_i$'den $o_j$'ye giden kenar; $E$: input $\mathbf{x}$ için output $\hat{y}$ ile hedef $y$ arasındaki loss.) Hesaplanması gereken: $\partial E / \partial w_{ij}$.
- Chain rule ile üç parçaya böl:

$$
\frac{\partial E}{\partial w_{ij}}
= \frac{\partial E}{\partial o_j}\frac{\partial o_j}{\partial w_{ij}}
= \underbrace{\frac{\partial E}{\partial o_j}}_{\text{loss w.r.t. output}}\;
\underbrace{\frac{\partial o_j}{\partial net_j}}_{\text{output w.r.t. activation}}\;
\underbrace{\frac{\partial net_j}{\partial w_{ij}}}_{\text{activation w.r.t. scalar product}}
$$

- **3. parça:** $net_j = \sum_k w_{kj} o_k$ toplamında $w_{ij}$'ye bağlı olan **tek** terim $w_{ij} o_i$:

$$
\frac{\partial net_j}{\partial w_{ij}} = \frac{\partial}{\partial w_{ij}} \sum_{k=1}^{n} w_{kj} o_k = \frac{\partial}{\partial w_{ij}} w_{ij} o_i = o_i
$$

- **2. parça:** logistic fonksiyon için

$$
\frac{\partial o_j}{\partial net_j} = \frac{\partial}{\partial net_j}\sigma(net_j) = \sigma(net_j)\big(1 - \sigma(net_j)\big) = o_j(1 - o_j)
$$

  Bu yüzden activation function her zaman (en azından parça parça) türevlenebilir seçilir.
- **1. parça:** $o_j$ bir **output** nöronuysa kolay: $\frac{\partial E}{\partial o_j} = \frac{\partial E}{\partial \hat{y}}$.
  - Loss $(y - \hat{y})^2$ ise: $\frac{\partial E}{\partial \hat{y}} = -2(y - \hat{y}) = 2(\hat{y} - y)$ (MSE). ($\frac{1}{2}$ çarpanlı versiyonda $\hat{y} - y$.)
  - Binary CE ise: $\frac{\partial E}{\partial \hat{y}} = -\frac{y}{\hat{y}} + \frac{1-y}{1-\hat{y}}$ (türetmesi aşağıda, Ek).

- **$w_5$ için sayısal hesap:**

$$
\frac{\partial E_{total}}{\partial w_5}
= \frac{\partial E_{total}}{\partial out_{o1}} \cdot \frac{\partial out_{o1}}{\partial sum_{o1}} \cdot \frac{\partial sum_{o1}}{\partial w_5}
$$

  - $E_{total} = \frac{1}{2}(target_1 - out_{o1})^2 + \frac{1}{2}(target_2 - out_{o2})^2$; ikinci terim $out_{o1}$'e bağlı değil:

$$
\frac{\partial E_{total}}{\partial out_{o1}} = 2 \cdot \tfrac{1}{2}(target_1 - out_{o1}) \cdot (-1) = out_{o1} - target_1 = 0.73492 - 0.05 = 0.68492
$$

  - $\dfrac{\partial out_{o1}}{\partial sum_{o1}} = out_{o1}(1 - out_{o1}) = 0.73492 \times 0.26508 = 0.19480$
  - $\dfrac{\partial sum_{o1}}{\partial w_5} = out_{h1} = 0.60108$

$$
\frac{\partial E_{total}}{\partial w_5} = 0.68492 \times 0.19480 \times 0.60108 = 0.08020,
\qquad
w_5^{new} = 0.5 - 0.6 \times 0.08020 = 0.45188 \quad (\eta = 0.6)
$$

- Benzer şekilde:

$$
\begin{aligned}
\frac{\partial E_{total}}{\partial w_6} &= 0.68492 \times 0.19480 \times 0.61538 = 0.08211, & w_6^{new} &= 0.6 - 0.6 \times 0.08211 = 0.55073 \\
\frac{\partial E_{total}}{\partial w_7} &= -0.17044 \times 0.17184 \times 0.60108 = -0.01760, & w_7^{new} &= 0.7 - 0.6 \times (-0.01760) = 0.71056 \\
\frac{\partial E_{total}}{\partial w_8} &= -0.17044 \times 0.17184 \times 0.61538 = -0.01803, & w_8^{new} &= 0.8 - 0.6 \times (-0.01803) = 0.81082
\end{aligned}
$$

  - $o_2$ için: $out_{o2} - target_2 = 0.77955 - 0.95 = -0.17044$, $out_{o2}(1-out_{o2}) = 0.17184$.
  - $o_2$'nin output'u hedefin **altında**, bu yüzden gradient negatif ve $w_7, w_8$ **artıyor**.
- Not: güncellemeler bir iteration'da **eski** ağırlıklarla hesaplanır; hidden layer gradient'lerinde de $w_5$'in eski değeri (0.5) kullanılır.

#### Hidden (inner) nöronlar

- $o_j$ bir iç/hidden nöronsa (son layer'da değilse) işler karışır: $\partial E / \partial o_j$ bilinmiyor.
- $E$'yi, $j$ nöronundan input alan **tüm** nöronların $A = \{u, v, \dots\}$ output'larının fonksiyonu olarak düşünürüz:

$$
\frac{\partial E(o_j)}{\partial o_j} = \frac{\partial E(o_u, o_v, \dots)}{\partial o_j}
$$

- Multivariable chain rule (toplam, çünkü $o_j$ loss'a birden çok yoldan etki ediyor):

$$
\frac{\partial E}{\partial o_j}
= \sum_{a \in A} \frac{\partial E}{\partial o_a}\frac{\partial o_a}{\partial o_j}
= \sum_{a \in A} \frac{\partial E}{\partial o_a}\frac{\partial o_a}{\partial net_a}\frac{\partial net_a}{\partial o_j}
= \sum_{a \in A} \frac{\partial E}{\partial o_a}\frac{\partial o_a}{\partial net_a}\, w_{ja}
$$

- Yani $o_j$'ye göre türev, **sonraki layer**'ın $o_a$ output'larına göre türevler biliniyorsa hesaplanabilir. $o_a$ output nöronuysa tamam; değilse her biri için bunu recursive olarak tekrarlarız. Backprop'un "back"i buradan: türevler output'tan input'a doğru, layer layer hesaplanır ve **yeniden kullanılır** (dynamic programming).
- **Delta notasyonu** (kompakt yazım): $\delta_j \equiv \dfrac{\partial E}{\partial net_j}$ tanımla. O zaman

$$
\delta_j = \sigma'(net_j)\sum_{a \in A} w_{ja}\,\delta_a,
\qquad
\frac{\partial E}{\partial w_{ij}} = \delta_j\, o_i
$$

  - Output nöronu için $\delta_j = \dfrac{\partial E}{\partial o_j}\,\sigma'(net_j)$.
  - Vektör hâli (layer $\ell$, $\mathbf{z}^{\ell} = \mathbf{W}^{\ell}\mathbf{a}^{\ell-1}$): $\boldsymbol{\delta}^{\ell} = \big((\mathbf{W}^{\ell+1})^\top \boldsymbol{\delta}^{\ell+1}\big) \odot \sigma'(\mathbf{z}^{\ell})$, $\nabla_{\mathbf{W}^{\ell}}E = \boldsymbol{\delta}^{\ell}(\mathbf{a}^{\ell-1})^\top$. Backward pass da forward gibi matris çarpımları.

#### Adım adım örnek: hidden layer ($w_1$)

- $A = \{o_1, o_2\}$, çünkü $h_1$'den input alan nöronlar bunlar:

$$
\frac{\partial E}{\partial out_{h1}}
= \frac{\partial E}{\partial out_{o1}}\frac{\partial out_{o1}}{\partial sum_{o1}}\frac{\partial sum_{o1}}{\partial out_{h1}}
+ \frac{\partial E}{\partial out_{o2}}\frac{\partial out_{o2}}{\partial sum_{o2}}\frac{\partial sum_{o2}}{\partial out_{h1}}
$$

$$
\frac{\partial E}{\partial w_1} = \frac{\partial E}{\partial out_{h1}}\cdot\frac{\partial out_{h1}}{\partial sum_{h1}}\cdot\frac{\partial sum_{h1}}{\partial w_1}
$$

  (son iki çarpan kolay). Açınca:

$$
\frac{\partial E}{\partial w_1}
= \frac{\partial E}{\partial out_{o1}}\frac{\partial out_{o1}}{\partial sum_{o1}}\frac{\partial sum_{o1}}{\partial out_{h1}}\frac{\partial out_{h1}}{\partial sum_{h1}}\frac{\partial sum_{h1}}{\partial w_1}
+ \frac{\partial E}{\partial out_{o2}}\frac{\partial out_{o2}}{\partial sum_{o2}}\frac{\partial sum_{o2}}{\partial out_{h1}}\frac{\partial out_{h1}}{\partial sum_{h1}}\frac{\partial sum_{h1}}{\partial w_1}
$$

- Output'un sadece 1 layer gerisindeyiz ve şimdiden **5 elemanlı** bir çarpımımız var; dikkatli olmazsak çok hızlı çok küçülür: **vanishing gradient!**
- $E_1$ ve $E_2$'yi ayrı ele alalım. Yeni gereken parçalar:
  - $sum_{o1} = out_{h1} w_5 + out_{h2} w_6 + b_2 \Rightarrow \dfrac{\partial sum_{o1}}{\partial out_{h1}} = w_5 = 0.5$
  - $sum_{o2} = out_{h1} w_7 + out_{h2} w_8 + b_2 \Rightarrow \dfrac{\partial sum_{o2}}{\partial out_{h1}} = w_7 = 0.7$
  - $\dfrac{\partial out_{h1}}{\partial sum_{h1}} = out_{h1}(1 - out_{h1}) = 0.23978$
  - $sum_{h1} = i_1 w_1 + i_2 w_3 + b_1 \Rightarrow \dfrac{\partial sum_{h1}}{\partial w_1} = i_1 = 0.1$
  - İlk iki çarpanlar ($0.68492 \times 0.19480$ ve $-0.17044 \times 0.17184$) **zaten hesaplanmıştı** (yeniden kullanım).

$$
\begin{aligned}
\frac{\partial E_1}{\partial w_1} &= 0.68492 \times 0.19480 \times 0.5 \times 0.23978 \times 0.1 = 0.00160 \\
\frac{\partial E_2}{\partial w_1} &= -0.17044 \times 0.17184 \times 0.7 \times 0.23978 \times 0.1 = -0.00049 \\
\frac{\partial E_{total}}{\partial w_1} &= 0.00160 - 0.00049 = 0.00110
\end{aligned}
$$

$$
w_1^{new} = 0.1 - 0.6 \times 0.00110 = 0.09933
$$

- Benzer şekilde: $w_2^{new} = 0.19919$, $w_3^{new} = 0.29667$, $w_4^{new} = 0.39597$ (önceden 0.2, 0.3, 0.4).
- **Son layer'a göre çok daha küçük güncellemelere dikkat et** ($w_5$: $-0.048$; $w_1$: $-0.0007$). Ve yeni bir training iteration'ına hazırız. Bu tek adım sonrası $E_{total}$: $0.24908 \to 0.24072$.

```python
import torch

x = torch.tensor([0.1, 0.5])
t = torch.tensor([0.05, 0.95])
W1 = torch.tensor([[0.1, 0.3], [0.2, 0.4]], requires_grad=True)  # satır = h1, h2
W2 = torch.tensor([[0.5, 0.6], [0.7, 0.8]], requires_grad=True)  # satır = o1, o2
b1, b2 = 0.25, 0.35

h = torch.sigmoid(W1 @ x + b1)          # [0.60108, 0.61538]
o = torch.sigmoid(W2 @ h + b2)          # [0.73492, 0.77955]
E = 0.5 * ((t - o) ** 2).sum()          # 0.24908
E.backward()                            # autograd = backprop
print(W2.grad)  # [[0.08020, 0.08211], [-0.01761, -0.01803]]  -> dE/dw5..w8
print(W1.grad)  # [[0.00111, 0.00554], [0.00134, 0.00670]]    -> dE/dw1, w3 / w2, w4
with torch.no_grad():
    W1 -= 0.6 * W1.grad                 # [[0.09934, 0.29668], [0.19920, 0.39598]]
    W2 -= 0.6 * W2.grad
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (slayttaki sayısal örneği autograd ile doğrular; son basamaklar yuvarlama nedeniyle slayttan ±1 farklı olabilir).

#### Vanishing / exploding gradient problemi

- Network derinse bu recursive ifade uzar: **küçük sayıların uzun bir çarpımı** sıfıra gider ve **kaybolur**! Bir nöron output layer'dan ne kadar uzaksa ifade o kadar uzun. Bu, alt layer'ların eğitilmesini engeller.
- Somut olarak: sigmoid için $\sigma'(z) \le 1/4$. $L$ layer'lık bir zincirde her layer bir $\sigma'(z)\,w$ çarpanı getirir; $|w| \le 1$ ise ilk layer'ın gradient'i en fazla $(1/4)^{L}$ ölçeğinde: 10 layer'da $\approx 10^{-6}$.
- Ya da tersine, o uzun çarpımdaki değerler 1'den büyükse saçma derecede büyük ağırlık güncellemeleri olur (**exploding**). Vanishing ya da exploding, fark etmez: model artık öğrenmez (GD'de ya hiç adım yok ya da çok büyük adımlar).

![Vanishing gradient: gradient output'tan input'a doğru küçülüyor; exploding gradient: input'a doğru patlıyor](../../../DL/fig/l04_p078_1.png)

- Bu, dikkatli olmazsak hâlâ karşılaştığımız büyük bir sorun. Bu yüzden bu kadar çok sofistike optimizer (ve ReLU, iyi init, batch norm, residual connection, gradient clipping) var.

### 4.8 Weight initialization

- Deep learning öncesi ANN'lerin bir diğer önemli sorunu initialization'dı. Şimdiye kadar sadece "ağırlıklar küçük rastgele sayılarla başlatılır" dedik.
- **Initialization** = $N$ = parametre sayısı olmak üzere, $N$ boyutlu uzayda başlangıç ağırlık değerlerini seçmek.
- Başlangıç değerleri training'i çoğu zaman ağır şekilde etkiler ("All you need is a good init", Mishkin & Matas, 2015). Doğru seçilirse optimization algoritmasına büyük avantaj sağlar; kötü seçilirse optimize etmek çok zorlaşır.
- Düzgün weight initialization stratejilerinin olmaması, NN'lerin uzun süre çalışmamasının sebeplerinden biri.
- (Meme: "Doğru init stratejisini seçmek" butonları vs "PyTorch default"a basmak. PyTorch'un `nn.Linear` default'u gerçekten makul bir şey yapıyor, aşağıda.)
- Neden hepsini **sıfır** (ya da aynı sabit) yapmıyoruz? Aynı layer'daki tüm nöronlar aynı output'u ve aynı gradient'i alır, hep aynı kalırlar (**symmetry**). Rastgelelik simetriyi kırar.

#### Deney 1: çok küçük ağırlıklar

- Tüm ağırlıkları sıfır ortalamalı, **standart sapması** 0.01 olan normal dağılımdan başlatalım; tanh activation ($\in [-1, +1]$), 6 layer, hidden boyut 4096:

![W = 0.01 * randn: layer 1'de std 0.49, layer 6'da 0.05; activation'lar sıfıra çöküyor](../../../DL/fig/l04_p084_1.png)

- Birkaç layer sonra activation'lar **çoğunlukla sıfır**. Backprop'ta $\partial E/\partial \mathbf{W}$ input activation'ıyla çarpıldığından gradient'ler de sıfıra gider. Network hiçbir şey öğrenmez.

#### Deney 2: biraz büyük ağırlıklar

- Standart sapmayı 0.05'e çıkaralım:

![W = 0.05 * randn: tüm layer'larda activation'lar -1 ve +1'de yığılıyor (saturation)](../../../DL/fig/l04_p085_1.png)

- Activation'lar neredeyse hemen **saturate** oluyor (patladı). Tanh'ın türevi orada sıfır, yerel gradient'ler sıfır. Network yine hiçbir şey öğrenmez.

#### Xavier (Glorot) initialization

- (Yöntemin mucidinin soyadıyla değil **adıyla** bilinmesi nadir bir durum: Xavier Glorot.)
- **Fikir:** init'i input sayısına bağla: std $= 1/\sqrt{D_{in}}$.

![Xavier: W = randn(Din, Dout) / sqrt(Din); tüm layer'larda activation'lar güzel ölçekli (std 0.63'ten 0.30'a)](../../../DL/fig/l04_p086_1.png)

- **Türetme** (neden $1/\sqrt{D_{in}}$?): $y = \sum_{i=1}^{D_{in}} w_i x_i$, $w_i$ ve $x_i$ bağımsız, sıfır ortalamalı olsun:

$$
\operatorname{Var}(y) = \sum_{i=1}^{D_{in}} \operatorname{Var}(w_i x_i) = \sum_{i=1}^{D_{in}} \operatorname{Var}(w_i)\operatorname{Var}(x_i) = D_{in}\operatorname{Var}(w)\operatorname{Var}(x)
$$

  - $\operatorname{Var}(y) = \operatorname{Var}(x)$ olsun istiyoruz (sinyal ne sönsün ne patlasın) → $\operatorname{Var}(w) = 1/D_{in}$ → std $= 1/\sqrt{D_{in}}$.
  - Deney 1'de $D_{in} = 4096$ için gereken std $1/64 \approx 0.0156$; 0.01 bunun altında (sönüm), 0.05 çok üstünde (saturation).
  - Glorot & Bengio'nun makalesindeki orijinal hâli forward ve backward'ı dengeleyen uzlaşma: $\operatorname{Var}(w) = \dfrac{2}{D_{in} + D_{out}}$.
- Xavier **zero-centered** bir activation varsayar (tanh, lineer bölgede $\approx$ identity).

#### Xavier + ReLU = sorun

![Tanh yerine ReLU: Xavier ile activation'lar layer'dan layer'a daralıp sıfıra çöküyor (std 0.58'den 0.10'a)](../../../DL/fig/l04_p087_1.png)

- ReLU ile activation'lar sıfıra çöküyor. Neden? ReLU input'un yarısını sıfırlar, varyansı her layer'da yaklaşık **yarıya** indirir.

#### Kaiming (He) initialization

- (He et al., *Delving Deep into Rectifiers: Surpassing Human-Level Performance on ImageNet Classification*, ICCV 2015.)
- Ağırlıklar $\mathcal{N}(0, 2/D_{in})$'den çekilir, yani **standart sapma** $\sqrt{2/D_{in}}$. ReLU ve varyantlarıyla iyi çalışır.
- **Türetme:** ReLU sonrası $\mathbb{E}[x^2] = \frac{1}{2}\operatorname{Var}(z)$ (simetrik $z$'nin pozitif yarısı kalır). Yani $\operatorname{Var}(y) = D_{in}\operatorname{Var}(w)\,\tfrac{1}{2}\operatorname{Var}(z_{\text{önceki}})$; korumak için $\operatorname{Var}(w) = 2/D_{in}$. Kaybolan yarıyı 2 çarpanı telafi eder.

![Kaiming init + ReLU: tüm layer'larda mean ~0.55, std ~0.82; activation'lar korunuyor](../../../DL/fig/l04_p088_1.png)

| Init | $\operatorname{Var}(w)$ | Uygun activation | PyTorch |
|---|---|---|---|
| Küçük sabit std (0.01) | $10^{-4}$ | — (derin network'te söner) | `nn.init.normal_(w, std=0.01)` |
| Xavier / Glorot | $1/D_{in}$ ya da $2/(D_{in}+D_{out})$ | tanh, sigmoid, lineer | `nn.init.xavier_normal_` |
| Kaiming / He | $2/D_{in}$ | ReLU ve varyantları | `nn.init.kaiming_normal_` |

```python
>>> w = torch.empty(3, 5)
>>> nn.init.kaiming_normal_(w, mode="fan_out", nonlinearity="relu")
```

> Kaynak: [torch.nn.init — PyTorch docs](https://docs.pytorch.org/docs/stable/nn.init.html) — pytorch/pytorch, [torch/nn/init.py#L619-L669](https://github.com/pytorch/pytorch/blob/9735b7ff1165f4c73ffcb22b526645e27a8bf44e/torch/nn/init.py#L619-L669)

```python
    fan, = ...
    std = gain * math.sqrt(2.0 / float(fan_in + fan_out))
```

- Yukarıdaki satır `xavier_normal_` içinden ([torch/nn/init.py#L512-L541](https://github.com/pytorch/pytorch/blob/9735b7ff1165f4c73ffcb22b526645e27a8bf44e/torch/nn/init.py#L512-L541)); `kaiming_normal_` ise `std = gain / math.sqrt(fan)` hesaplar, ReLU için `gain` $= \sqrt{2}$, yani std $= \sqrt{2/\text{fan\_in}}$. (İlk satır özet amaçlı kısaltıldı; asıl kodda `fan_in, fan_out = _calculate_fan_in_and_fan_out(tensor)`.)

- PyTorch'un `nn.Linear` default'u:

```python
    def reset_parameters(self) -> None:
        """
        Resets parameters based on their initialization used in ``__init__``.
        """
        # Setting a=sqrt(5) in kaiming_uniform is the same as initializing with
        # uniform(-1/sqrt(in_features), 1/sqrt(in_features)). For details, see
        # https://github.com/pytorch/pytorch/issues/57109
        init.kaiming_uniform_(self.weight, a=math.sqrt(5))
        if self.bias is not None:
            fan_in, _ = init._calculate_fan_in_and_fan_out(self.weight)
            bound = 1 / math.sqrt(fan_in) if fan_in > 0 else 0
            init.uniform_(self.bias, -bound, bound)
```

> Kaynak: [torch.nn.Linear — PyTorch docs](https://docs.pytorch.org/docs/stable/generated/torch.nn.Linear.html) — pytorch/pytorch, [torch/nn/modules/linear.py#L117-L128](https://github.com/pytorch/pytorch/blob/9735b7ff1165f4c73ffcb22b526645e27a8bf44e/torch/nn/modules/linear.py#L117-L128)

- Yani default, $U(-1/\sqrt{D_{in}}, 1/\sqrt{D_{in}})$: varyansı $1/(3D_{in})$, Xavier'den de küçük. Derin ReLU network'lerinde açıkça Kaiming init çağırmak mantıklı (torchvision ResNet bunu yapıyor, Lecture 6).

### 4.9 Büyük resim: 2010 öncesi ve sonrası

- 90'larda topluluk 2010'lara kadar hâlâ çok şüpheciydi.
- ANN'ler universal function approximator; yeterli veri (+ donanım) ve dikkatli ayarla "her şeyi" öğrenebilirler. 1980'lerden beri nasıl kurulacaklarını ve eğitileceklerini biliyoruz.
- 1990'larda SVM'ler (1995) ve Random Forest'lar (2001) tarafından gölgede kaldılar.

| Sorun (< ~2010) | Sonra (> ~2010) |
|---|---|
| Non-convex optimization, global optimum garantisi yok | Aynı, ama güvenilir şekilde daha iyi sonuçlar bulmakta daha iyiyiz |
| Black-box model, sınırlı explainability / interpretability | Artık birçok XAI tekniği var ama tam açıklanabilirlikten hâlâ uzağız |
| Yavaş eğitim, çok veri ister | GPU'lar ve büyük dataset'ler muazzam yardım etti; GPU erişimine bağımlılık ise bir sorun |
| Weight initialization oyun bozandı | X. Glorot ve K. He sayesinde "çözüldü" |
| Vanishing gradient problemi | Yeni optimizer'lar ve activation function'lar çok yardımcı oldu |
| Güçlü regularization ihtiyacı | Artık bunun için birçok teknik var |

### 4.10 Ek: cross-entropy türevi

- Output $o_k^x$ (sigmoid output'ları), hedef $t_k^x$, örnek $x$ için:

$$
\begin{aligned}
\frac{\partial E_x}{\partial o_j^x}
&= \frac{\partial}{\partial o_j^x}\left(-\sum_k \big[t_k^x\log(o_k^x) + (1 - t_k^x)\log(1 - o_k^x)\big]\right) \\
&= -\frac{\partial}{\partial o_j^x}\big[t_j^x\log(o_j^x) + (1 - t_j^x)\log(1 - o_j^x)\big] \\
&= -\left(\frac{t_j^x}{o_j^x} - \frac{1 - t_j^x}{1 - o_j^x}\right) \qquad \text{(chain rule: } \tfrac{d}{do}\log(1-o) = -\tfrac{1}{1-o}\text{)} \\
&= -\frac{t_j^x}{o_j^x} + \frac{1 - t_j^x}{1 - o_j^x}
\end{aligned}
$$

  - 2. satır: toplamda sadece $k = j$ terimi $o_j^x$'e bağlı.
- Bunu sigmoid türeviyle $o_j(1-o_j)$ çarparsak:

$$
\frac{\partial E_x}{\partial net_j} = \left(-\frac{t_j}{o_j} + \frac{1 - t_j}{1 - o_j}\right) o_j(1 - o_j) = -t_j(1 - o_j) + (1 - t_j)o_j = o_j - t_j
$$

  Sigmoid'in küçük türevi tamamen sadeleşti; MSE + sigmoid'de ise $\delta = (o - t)\,o(1-o)$, yani $o$ saturate olunca (yanlış bile olsa) öğrenme durur. Classification'da CE tercih edilmesinin bir nedeni bu.

### Sık yapılan hatalar / sınav tuzakları

- Activation olmadan (ya da lineer activation ile) kaç layer koyarsan koy model **lineer**; XOR'u çözemez.
- "Universal approximator" = **var olma** teoremi; gradient descent'in o ağırlıkları bulacağını veya modelin genelleyeceğini garanti etmez.
- Sigmoid'in maksimum türevi $1/4$; tanh'ınki $1$. Sigmoid output'u zero-centered değil, tanh'ınki öyle.
- ReLU saturate olmaz ($x>0$'da) ama **dead neuron** yaratabilir; Leaky ReLU / PReLU / ELU bunu çözer.
- MSE, Gaussian NLL'in özel hâli; binary CE, Bernoulli NLL'i; CE, categorical NLL'i. "CE == NLL == log loss".
- PyTorch'ta `nn.CrossEntropyLoss`'a **logit** ver, softmax'lanmış olasılık verme (iki kez softmax olur). Binary için `BCEWithLogitsLoss` + ham logit.
- Gradient formülünde işaret: $\frac{\partial}{\partial \hat{y}}(y - \hat{y})^2 = -2(y - \hat{y})$; eksiyi unutma.
- Backprop'ta bir iteration içindeki tüm gradient'ler **eski** ağırlıklarla hesaplanır; önce $w_5$'i güncelleyip sonra $w_1$'in gradient'inde yeni $w_5$'i kullanmak yanlış.
- Hidden nöronun gradient'i, onu besleyen **tüm** sonraki nöronlar üzerinden **toplam**dır (sadece biri değil).
- Dropout test'te kapalı; ya test'te $(1-p)$ ile ölçekle ya da (inverted) training'de $1/(1-p)$ ile. `model.eval()`'i unutma.
- Init: "N(0, 2/D_in)" ifadesinde $2/D_{in}$ **varyans**; std $\sqrt{2/D_{in}}$. `0.01 * randn` std'si 0.01 (varyansı $10^{-4}$).
- Tüm ağırlıkları sıfırla başlatma: simetri kırılmaz.
- Network boyutunu küçültmek yerine regularization ile kapasiteyi kontrol et.

### Endüstride

- MLP'ler tabular veride, recommendation sistemlerinin üst katmanlarında ve transformer'ların içindeki **feed-forward** bloklarında (genelde GELU/SwiGLU ile) her yerde.
- Hidden activation olarak default ReLU (CNN'ler) ve GELU/SiLU (transformer'lar, LLaMA'da SwiGLU).
- Backprop'u kimse elle yazmıyor: PyTorch autograd, JAX `grad`. Elle yazılan özel bir op'u `torch.autograd.gradcheck` ile sayısal kontrol et.
- Loss seçimi: `nn.CrossEntropyLoss` (`label_smoothing` parametresiyle), `nn.BCEWithLogitsLoss` (`pos_weight` ile imbalanced binary/multi-label), `nn.MSELoss` / `nn.HuberLoss` (outlier'a dayanıklı regression).
- Weight decay: modern eğitimde `torch.optim.AdamW(..., weight_decay=0.01–0.1)`.
- Vanishing/exploding'e karşı: Kaiming init, BatchNorm/LayerNorm, residual connection ve `torch.nn.utils.clip_grad_norm_`.
- scikit-learn'de hızlı baseline: `sklearn.neural_network.MLPClassifier` (default ReLU + Adam + L2 `alpha`).

### Pratik

1. 2-2-1 bir MLP'de (bias'lar dahil) kaç parametre var? → $2 \cdot 2 + 2 + 2 \cdot 1 + 1 = 9$.
2. 784-512-512-10 MLP'nin parametre sayısı? → $784\cdot512 + 512 + 512\cdot512 + 512 + 512\cdot10 + 10 = 669{,}706$.
3. $\sigma(0)$ ve $\sigma'(0)$? → $0.5$ ve $0.25$.
4. Logit'ler $\mathbf{z} = [2, 1, 0]$, doğru sınıf 0. Softmax ve CE? → $p \approx [0.665, 0.245, 0.090]$, $L = -\log 0.665 \approx 0.408$; $\partial L/\partial \mathbf{z} = [-0.335, 0.245, 0.090]$.
5. Slayttaki örnekte $\partial E/\partial b_2$ (iki output'un ortak bias'ı)? → $\delta_{o1} + \delta_{o2} = 0.68492 \cdot 0.19480 + (-0.17044)(0.17184) \approx 0.1334 - 0.0293 = 0.1041$.
6. 4096 → 4096 bir ReLU layer için Kaiming std? → $\sqrt{2/4096} \approx 0.0221$. Xavier ($1/\sqrt{D_{in}}$)? → $0.0156$.
7. Dropout $p = 0.2$ (düşürme olasılığı). Inverted dropout training'de aktif nöronları kaçla çarpar? → $1/0.8 = 1.25$.
8. Neden çıktı layer'ında MSE + sigmoid yerine CE + sigmoid? → CE'de $\delta = o - t$; MSE'de $\delta = (o - t)\,o(1-o)$, saturate olmuş yanlış bir output'ta gradient neredeyse sıfır olur.

### Kaynaklar

- Prince, S. J. D. (2023). *Understanding Deep Learning*, Bölüm 3 (Shallow networks), 4 (Deep networks), 5 (Loss functions), 7 (Gradients and initialization). MIT Press. [udlbook.github.io/udlbook](https://udlbook.github.io/udlbook/)
- Rumelhart, D. E., Hinton, G. E., Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323, 533–536. [doi:10.1038/323533a0](https://doi.org/10.1038/323533a0)
- Werbos, P. J. (1974). *Beyond Regression: New Tools for Prediction and Analysis in the Behavioral Sciences*. PhD thesis, Harvard University.
- Minsky, M., Papert, S. (1969). *Perceptrons: An Introduction to Computational Geometry*. MIT Press.
- Cybenko, G. (1989). Approximation by superpositions of a sigmoidal function. *Mathematics of Control, Signals and Systems*, 2, 303–314. [doi:10.1007/BF02551274](https://doi.org/10.1007/BF02551274)
- Glorot, X., Bengio, Y. (2010). Understanding the difficulty of training deep feedforward neural networks. *AISTATS 2010*. [PMLR 9:249–256](https://proceedings.mlr.press/v9/glorot10a.html)
- He, K., Zhang, X., Ren, S., Sun, J. (2015). Delving Deep into Rectifiers: Surpassing Human-Level Performance on ImageNet Classification. *ICCV 2015*. [arXiv:1502.01852](https://arxiv.org/abs/1502.01852)
- Mishkin, D., Matas, J. (2015). All you need is a good init. *ICLR 2016*. [arXiv:1511.06422](https://arxiv.org/abs/1511.06422)
- Hinton, G. E. et al. (2012). Improving neural networks by preventing co-adaptation of feature detectors. [arXiv:1207.0580](https://arxiv.org/abs/1207.0580)
- Srivastava, N. et al. (2014). Dropout: A Simple Way to Prevent Neural Networks from Overfitting. *JMLR*, 15, 1929–1958. [jmlr.org/papers/v15/srivastava14a](https://jmlr.org/papers/v15/srivastava14a.html)
- Krizhevsky, A., Sutskever, I., Hinton, G. (2012). ImageNet Classification with Deep Convolutional Neural Networks. *NeurIPS 2012*. [papers.nips.cc](https://papers.nips.cc/paper/4824-imagenet-classification-with-deep-convolutional-neural-networks)
- Clevert, D.-A., Unterthiner, T., Hochreiter, S. (2015). Fast and Accurate Deep Network Learning by Exponential Linear Units (ELUs). [arXiv:1511.07289](https://arxiv.org/abs/1511.07289)
- Ramachandran, P., Zoph, B., Le, Q. V. (2017). Searching for Activation Functions. [arXiv:1710.05941](https://arxiv.org/abs/1710.05941)
- Hendrycks, D., Gimpel, K. (2016). Gaussian Error Linear Units (GELUs). [arXiv:1606.08415](https://arxiv.org/abs/1606.08415)
- CS231n: Neural Networks Part 1–2 (activation functions, init, dropout). [cs231n.github.io/neural-networks-1](https://cs231n.github.io/neural-networks-1/), [neural-networks-2](https://cs231n.github.io/neural-networks-2/)
- Goodfellow, Bengio, Courville (2016). *Deep Learning*, Bölüm 6 (Deep Feedforward Networks), 7 (Regularization). [deeplearningbook.org](https://www.deeplearningbook.org/)
- Zhang et al. *Dive into Deep Learning*, Bölüm 5 (Multilayer Perceptrons). [d2l.ai/chapter_multilayer-perceptrons](https://d2l.ai/chapter_multilayer-perceptrons/index.html)
