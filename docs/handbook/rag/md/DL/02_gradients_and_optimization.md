---
course: DL
course_title: "Deep Learning"
title: "Lecture 2 — Gradients and Optimization"
language: tr
source: DL/02_gradients_and_optimization.md
covers:
  - "Vector gradient, Hessian, Jacobian ve matrix gradient: tanımlar ve adım adım çözülmüş örnekler"
  - "Multivariate chain rule ve işe yarayan matrix calculus identity'leri"
  - "Optimization problemi: $\\arg\\min$, analitik çözüm vs iteratif yöntemler, Newton-Raphson ve secant"
  - "Gradient descent: algoritma, learning rate, convexity, durma kriteri"
  - "Momentum, batch / mini-batch / stochastic GD, iteration ve epoch"
  - "PyTorch'ta aynı şeyler: elle gradient, `autograd`, `torch.optim`"
  - "Matematik tazelemek için önerilen kitap: Deisenroth, Faisal, Ong, *Mathematics for Machine Learning* — [mml-book.github.io](https://mml-book.github.io/) (özellikle Bölüm 5: Vector Calculus, Bölüm 7: Continuous Optimization)."
sections:
  - {line: 48, title: "2.1 Vector gradient"}
  - {line: 69, title: "2.2 Second-order gradient: Hessian"}
  - {line: 90, title: "2.3 Örnek: quadratic form'un 1. ve 2. gradient'i"}
  - {line: 137, title: "2.4 Jacobian (vector-valued fonksiyonlar)"}
  - {line: 155, title: "2.5 Matrix gradient"}
  - {line: 183, title: "2.6 Chain rule örneği"}
  - {line: 210, title: "2.7 İşe yarayan identity'ler"}
  - {line: 281, title: "2.8 Optimization"}
  - {line: 310, title: "2.9 Newton-Raphson (approximate root finding)"}
  - {line: 396, title: "2.10 Gradient descent (steepest descent)"}
  - {line: 490, title: "2.11 Convexity"}
  - {line: 518, title: "2.12 Momentum"}
  - {line: 551, title: "2.13 Batch'ler, iteration ve epoch"}
  - {line: 620, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 631, title: "Endüstride"}
  - {line: 638, title: "Pratik"}
  - {line: 646, title: "Kaynaklar"}
---

## Lecture 2 — Gradients and Optimization

**Bu bölümde:**

- Vector gradient, Hessian, Jacobian ve matrix gradient: tanımlar ve adım adım çözülmüş örnekler
- Multivariate chain rule ve işe yarayan matrix calculus identity'leri
- Optimization problemi: $\arg\min$, analitik çözüm vs iteratif yöntemler, Newton-Raphson ve secant
- Gradient descent: algoritma, learning rate, convexity, durma kriteri
- Momentum, batch / mini-batch / stochastic GD, iteration ve epoch
- PyTorch'ta aynı şeyler: elle gradient, `autograd`, `torch.optim`

- Matematik tazelemek için önerilen kitap: Deisenroth, Faisal, Ong, *Mathematics for Machine Learning* — [mml-book.github.io](https://mml-book.github.io/) (özellikle Bölüm 5: Vector Calculus, Bölüm 7: Continuous Optimization).

### 2.1 Vector gradient

- **Tanım:** $m$ değişkenli, **scalar** değerli bir fonksiyon $g : \mathbb{R}^m \to \mathbb{R}$, $g(\mathbf{w}) = g(w_1, \dots, w_m)$ olsun. $g$ türevlenebilirse, $\mathbf{w}$'ye göre vector gradient'i:

$$
\frac{\partial g}{\partial \mathbf{w}} = \left( \frac{\partial g}{\partial w_1}, \dots, \frac{\partial g}{\partial w_m} \right)^\top = \nabla g = \nabla_{\mathbf{w}}\, g
$$

- Yani her değişkene göre kısmi türevleri alt alta dizersin; sonuç $\mathbf{w}$ ile aynı boyutta ($m$) bir vektör.
- **Sezgi:** gradient, fonksiyonun **en hızlı arttığı yönü** gösterir; uzunluğu o yöndeki eğimin büyüklüğü.
- Bunu şöyle düşün: sisli bir dağdasın, sadece ayağının altındaki eğimi hissedebiliyorsun. Gradient "en dik yokuş yukarı" yönü; aşağı inmek istiyorsan tam tersine ($-\nabla g$) adım atarsın. Gradient descent'in bütün fikri bu.

**Örnek:** $f(\mathbf{x}) = x_1^2 x_2^3$, $\mathbf{x} \in \mathbb{R}^2$.

- $x_1$'e göre türevde $x_2^3$ sabit: $\frac{\partial f}{\partial x_1} = 2x_1 x_2^3$
- $x_2$'ye göre türevde $x_1^2$ sabit: $\frac{\partial f}{\partial x_2} = 3x_1^2 x_2^2$

$$
\frac{\partial f}{\partial \mathbf{x}} = \left( 2x_1 x_2^3,\; 3x_1^2 x_2^2 \right)^\top
$$

### 2.2 Second-order gradient: Hessian

- $g$'nin $\mathbf{w}$'ye göre ikinci dereceden gradient'i, **Hessian matrix**:

$$
\frac{\partial^2 g}{\partial \mathbf{w}^2} = \mathbf{H} =
\begin{bmatrix}
\frac{\partial^2 g}{\partial w_1^2} & \cdots & \frac{\partial^2 g}{\partial w_1 \partial w_m} \\
\vdots & \ddots & \vdots \\
\frac{\partial^2 g}{\partial w_m \partial w_1} & \cdots & \frac{\partial^2 g}{\partial w_m^2}
\end{bmatrix} \in \mathbb{R}^{m \times m}
$$

- İkinci kısmi türevler sürekli ise ($g \in C^2$, Schwarz/Clairaut teoremi) $\frac{\partial^2 g}{\partial w_i \partial w_j} = \frac{\partial^2 g}{\partial w_j \partial w_i}$, yani Hessian **simetriktir**. Deep learning'de karşılaştığımız düzgün fonksiyonlarda hep böyle.
- **Sezgi:** gradient eğimi, Hessian **eğriliği** (curvature) anlatır. Hessian positive definite ise o noktada fonksiyon "çanak" gibi yukarı kıvrılır (local minimum adayı).

**Örnek:** $g(\mathbf{w}) = \sum_{i=1}^m a_i w_i = \mathbf{a}^\top \mathbf{w}$, $\mathbf{a}$ sabit vektör.

- $\frac{\partial g}{\partial w_i} = a_i$ olduğu için $\frac{\partial g}{\partial \mathbf{w}} = (a_1, \dots, a_m)^\top = \mathbf{a}$.
- $\mathbf{a}$ $\mathbf{w}$'ye bağlı değil, tekrar türev alınca her şey 0: Hessian **sıfır matris**. (Linear fonksiyonun eğriliği yok, düz bir düzlem.)

### 2.3 Örnek: quadratic form'un 1. ve 2. gradient'i

- $g(\mathbf{w}) = \mathbf{w}^\top \mathbf{A} \mathbf{w} = \sum_{i=1}^m \sum_{j=1}^m w_i w_j a_{ij} \in \mathbb{R}$, $\mathbf{A} = (a_{ij})$ sabit kare matris, $\mathbf{w} \in \mathbb{R}^m$.

**Adım 1 — $w_1$'e göre türev.** Toplamda $w_1$'in geçtiği terimleri üç gruba ayır:

- $i = 1$, $j > 1$: $w_1 w_j a_{1j}$ → türevi $\sum_{j>1} w_j a_{1j}$
- $j = 1$, $i > 1$: $w_i w_1 a_{i1}$ → türevi $\sum_{i>1} w_i a_{i1}$
- $i = j = 1$: $w_1^2 a_{11}$ → türevi $2 w_1 a_{11}$

$$
\frac{\partial g}{\partial w_1} = \sum_{j>1} w_j a_{1j} + \sum_{i>1} w_i a_{i1} + 2 w_1 a_{11}
= \sum_{j=1}^m w_j a_{1j} + \sum_{i=1}^m w_i a_{i1}
$$

- ($2w_1a_{11}$'i iki toplama birer $w_1 a_{11}$ olarak dağıttık.)
- İlk toplam $\mathbf{A}\mathbf{w}$'nin 1. elemanı, ikinci toplam $\mathbf{A}^\top \mathbf{w}$'nin 1. elemanı.

**Adım 2 — tüm bileşenler.** Aynısı her $w_k$ için geçerli:

$$
\frac{\partial g}{\partial \mathbf{w}} =
\begin{bmatrix}
\sum_{j} w_j a_{1j} + \sum_{i} w_i a_{i1} \\
\vdots \\
\sum_{j} w_j a_{mj} + \sum_{i} w_i a_{im}
\end{bmatrix}
= \mathbf{A}\mathbf{w} + \mathbf{A}^\top \mathbf{w} = (\mathbf{A} + \mathbf{A}^\top)\mathbf{w}
$$

- $\mathbf{A}$ simetrikse: $\frac{\partial g}{\partial \mathbf{w}} = 2\mathbf{A}\mathbf{w}$. (Skaler $a w^2$'nin türevi $2aw$ ile birebir aynı kalıp.)

**Adım 3 — Hessian.** $(\mathbf{A}+\mathbf{A}^\top)\mathbf{w}$'nin $k$. bileşenini $w_l$'ye göre türetince $a_{kl} + a_{lk}$:

$$
\frac{\partial^2 g}{\partial \mathbf{w}^2} =
\begin{bmatrix}
2a_{11} & \cdots & a_{1m} + a_{m1} \\
\vdots & \ddots & \vdots \\
a_{m1} + a_{1m} & \cdots & 2a_{mm}
\end{bmatrix}
= \mathbf{A} + \mathbf{A}^\top
$$

- $\mathbf{A}$ simetrikse Hessian $= 2\mathbf{A}$.
- Neden önemli: MSE gibi loss'lar quadratic form'dur. Linear regression'da loss $\|\mathbf{X}\mathbf{w} - \mathbf{y}\|^2$, Hessian'ı $2\mathbf{X}^\top\mathbf{X}$ (her zaman positive semi-definite → convex).

### 2.4 Jacobian (vector-valued fonksiyonlar)

- Kavramları **vector-valued** fonksiyonlara genelleştirebiliriz: $\mathbf{g} : \mathbb{R}^m \to \mathbb{R}^n$, $\mathbf{g}(\mathbf{w}) = (g_1(\mathbf{w}), \dots, g_n(\mathbf{w}))^\top$.
- $\mathbf{g}$'nin birinci türevine **Jacobian matrix** denir. Slayttaki yazım (her **sütun** bir output'un gradient'i):

$$
\frac{\partial \mathbf{g}}{\partial \mathbf{w}} =
\begin{bmatrix}
\frac{\partial g_1}{\partial w_1} & \cdots & \frac{\partial g_n}{\partial w_1} \\
\vdots & \ddots & \vdots \\
\frac{\partial g_1}{\partial w_m} & \cdots & \frac{\partial g_n}{\partial w_m}
\end{bmatrix}_{m \times n} = \mathbf{J}_{\mathbf{g}} \in \mathbb{R}^{m \times n}
$$

- Dikkat, **layout convention**: bu "denominator layout" (gradient'ler sütun). Pek çok kitap (MML book, PyTorch `jacobian`) **numerator layout** kullanır: $\mathbf{J} \in \mathbb{R}^{n \times m}$, $J_{ij} = \partial g_i / \partial w_j$ (her **satır** bir output). İkisi birbirinin transpozu; hangisini kullandığını bir kere seç ve tutarlı ol.
- Bilinen türev kuralları (çarpım, bölüm, bileşke/chain rule) aynen geçerli.
- $n = 1$ ise Jacobian gradient'e indirgenir; Hessian da aslında gradient'in Jacobian'ı.

### 2.5 Matrix gradient

- Bir $m \times n$ matris $\mathbf{W} = (w_{ij})$ alan scalar fonksiyon: $g : \mathbb{R}^{m \times n} \to \mathbb{R}$, $g(\mathbf{W}) = g(w_{11}, \dots, w_{ij}, \dots, w_{mn})$. Örneğin determinant.
- Matrix gradient $\mathbf{W}$ ile **aynı boyutta**:

$$
\frac{\partial g}{\partial \mathbf{W}} =
\begin{bmatrix}
\frac{\partial g}{\partial w_{11}} & \cdots & \frac{\partial g}{\partial w_{1n}} \\
\vdots & \ddots & \vdots \\
\frac{\partial g}{\partial w_{m1}} & \cdots & \frac{\partial g}{\partial w_{mn}}
\end{bmatrix}_{m \times n}
$$

- Neural network'te tam olarak buna ihtiyacımız var: loss scalar, bir katmanın ağırlıkları matris $\mathbf{W}$; `W.grad` da $\mathbf{W}$ ile aynı shape'te.

**Örnek:** $g(\mathbf{A}) = \mathbf{w}^\top \mathbf{A} \mathbf{w}$, bu sefer $\mathbf{w} \in \mathbb{R}^m$ sabit, değişken $\mathbf{A}$.

- $g = \sum_i \sum_j w_i w_j a_{ij}$; $a_{ij}$ sadece bir terimde geçiyor:

$$
\frac{\partial g}{\partial a_{ij}} = w_i w_j
\quad\Rightarrow\quad
\frac{\partial g}{\partial \mathbf{A}} = \mathbf{w}\mathbf{w}^\top
$$

- (outer product: $(i,j)$ elemanı $w_i w_j$.)

### 2.6 Chain rule örneği

- $h : \mathbb{R} \to \mathbb{R}$, $h(t) = (f \circ \mathbf{g})(t)$ olsun:

$$
f : \mathbb{R}^2 \to \mathbb{R},\quad f(\mathbf{x}) = \exp(x_1 x_2^2),
\qquad
\mathbf{g} : \mathbb{R} \to \mathbb{R}^2,\quad \mathbf{g}(t) = \begin{bmatrix} t\cos t \\ t \sin t \end{bmatrix}
$$

- $h$'nin $t$'ye göre türevi? Boyutlara bak: $\frac{\partial f}{\partial \mathbf{x}} \in \mathbb{R}^{1 \times 2}$ (satır), $\frac{\partial \mathbf{g}}{\partial t} \in \mathbb{R}^{2 \times 1}$ (sütun). Çarpım $1 \times 1$, yani scalar, olması gerektiği gibi.

$$
\begin{aligned}
\frac{dh}{dt} &= \frac{\partial f}{\partial \mathbf{x}} \frac{\partial \mathbf{x}}{\partial t}
= \begin{bmatrix} \frac{\partial f}{\partial x_1} & \frac{\partial f}{\partial x_2} \end{bmatrix}
\begin{bmatrix} \frac{\partial x_1}{\partial t} \\ \frac{\partial x_2}{\partial t} \end{bmatrix} \\
&= \begin{bmatrix} \exp(x_1 x_2^2)\, x_2^2 & 2\exp(x_1 x_2^2)\, x_1 x_2 \end{bmatrix}
\begin{bmatrix} \cos t - t\sin t \\ \sin t + t\cos t \end{bmatrix} \\
&= \exp(x_1 x_2^2)\Big( x_2^2 (\cos t - t \sin t) + 2 x_1 x_2 (\sin t + t \cos t) \Big)
\end{aligned}
$$

- Burada $x_1 = t\cos t$, $x_2 = t\sin t$.
- Adımlar: $\partial x_1/\partial t$ için çarpım kuralı: $(t\cos t)' = \cos t - t\sin t$; $(t \sin t)' = \sin t + t\cos t$.
- **Sezgi:** $t$ biraz değişince, bu değişim iki yoldan ($x_1$ ve $x_2$ üzerinden) $f$'ye ulaşır; chain rule iki yolun katkısını **toplar**. Backpropagation (Lecture 4) tam olarak bu kuralın network üzerinde sistematik uygulanması.

### 2.7 İşe yarayan identity'ler

$$
\frac{\partial f(\mathbf{X})^\top}{\partial \mathbf{X}} = \left( \frac{\partial f(\mathbf{X})}{\partial \mathbf{X}} \right)^\top
\qquad
\frac{\partial \operatorname{tr}(f(\mathbf{X}))}{\partial \mathbf{X}} = \operatorname{tr}\left( \frac{\partial f(\mathbf{X})}{\partial \mathbf{X}} \right)
$$

$$
\frac{\partial \mathbf{x}^\top \mathbf{a}}{\partial \mathbf{x}} = \mathbf{a}^\top,
\qquad
\frac{\partial \mathbf{a}^\top \mathbf{x}}{\partial \mathbf{x}} = \mathbf{a}^\top,
\qquad
\frac{\partial \mathbf{a}^\top \mathbf{X} \mathbf{b}}{\partial \mathbf{X}} = \mathbf{a}\mathbf{b}^\top,
\qquad
\frac{\partial \mathbf{x}^\top \mathbf{B} \mathbf{x}}{\partial \mathbf{x}} = \mathbf{x}^\top (\mathbf{B} + \mathbf{B}^\top)
$$

- Bu identity'ler (MML book'taki gibi) **numerator layout**'ta yazılı: vektöre göre scalar türev **satır** vektör çıkıyor ($\mathbf{a}^\top$). 2.1'deki sütun tanımının transpozu; yine convention meselesi.
- $\mathbf{a}^\top\mathbf{X}\mathbf{b}$ örneği 2.5'teki $\mathbf{w}^\top\mathbf{A}\mathbf{w}$'nin genellemesi ($\mathbf{a} = \mathbf{b} = \mathbf{w}$ koy → $\mathbf{w}\mathbf{w}^\top$).

#### PyTorch ile kontrol

```python
>>> def exp_reducer(x):
...     return x.exp().sum(dim=1)
>>> inputs = torch.rand(2, 2)
>>> jacobian(exp_reducer, inputs)
tensor([[[1.4917, 2.4352],
         [0.0000, 0.0000]],
        [[0.0000, 0.0000],
         [2.4369, 2.3799]]])
```

> Kaynak: [torch.autograd.functional.jacobian — PyTorch docs](https://docs.pytorch.org/docs/stable/generated/torch.autograd.functional.jacobian.html) — pytorch/pytorch, [torch/autograd/functional.py#L643-L653](https://github.com/pytorch/pytorch/blob/5d419bd8ef3d7bcfc1016a30359137a8089f54f7/torch/autograd/functional.py#L643-L653) (xdoctest yorum satırları çıkarıldı; değerler rastgele input'a bağlı)

- Output shape'i `(output_shape, input_shape)` → PyTorch numerator layout kullanıyor.

```python
>>> def pow_reducer(x):
...     return x.pow(3).sum()
>>> inputs = torch.rand(2, 2)
>>> hessian(pow_reducer, inputs)
tensor([[[[5.2265, 0.0000],
          [0.0000, 0.0000]],
         [[0.0000, 4.8221],
          [0.0000, 0.0000]]],
        [[[0.0000, 0.0000],
          [1.9456, 0.0000]],
         [[0.0000, 0.0000],
          [0.0000, 3.2550]]]])
```

> Kaynak: [torch.autograd.functional.hessian — PyTorch docs](https://docs.pytorch.org/docs/stable/generated/torch.autograd.functional.hessian.html) — pytorch/pytorch, [torch/autograd/functional.py#L910-L924](https://github.com/pytorch/pytorch/blob/5d419bd8ef3d7bcfc1016a30359137a8089f54f7/torch/autograd/functional.py#L910-L924) (xdoctest yorum satırları çıkarıldı)

- $\sum x_i^3$'ün Hessian'ı diyagonal, elemanları $6x_i$ (değişkenler birbirine karışmıyor).

```python
import torch

# f(x) = x1^2 * x2^3 ; analitik gradient: (2 x1 x2^3, 3 x1^2 x2^2)
x = torch.tensor([1.5, -2.0], requires_grad=True)
f = x[0] ** 2 * x[1] ** 3
f.backward()
print(x.grad)                                   # autograd
x1, x2 = x.detach()
print(torch.stack([2 * x1 * x2**3, 3 * x1**2 * x2**2]))  # elle
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 2.8 Optimization

- Mühendisliğin tamamı **optimal** tasarımla ilgili: algoritmalar (CS), makineler (ME), binalar (CE), devreler (EE), sistemler (IE)...
- Şaşırtıcı değil, machine learning de çok sık optimization problemi içerir.
- Learning açısından optimization: genellikle **prediction error'u minimum** yapan model parametrelerini bulmak.

#### Tanım

$$
\theta^\star = \arg\min_{\theta} f(\theta) \quad (\text{olası kısıtlarla})
$$

- $\theta \in \mathbb{R}^n$: optimization variable; $f : \mathbb{R}^n \to \mathbb{R}$: **objective function** (ML'de loss/cost).
- $f(\theta)$'yı maksimize etmek, $-f(\theta)$'yı minimize etmekle aynı; o yüzden her şeyi minimization olarak ele alırız.
- Varsayımlarımıza göre bir sürü yöntem var: $\theta$ discrete mi continuous mu; $f$ linear mı, türevlenebilir mi, convex mi...

#### Analitik çözüm

- Calculus: $f$'nin minimumu $\frac{\partial f}{\partial \theta} = 0$ olan bir noktadadır (gerekli koşul; saddle point ve maximum'larda da sıfır). Bu denklemi analitik çözebiliyorsak mükemmel.
- Ama analitik çözüm çoğu zaman mümkün değil (neural network'lerde hiç değil).
- Gradient'i yine de hesaplayabiliyorsak şu algoritma aileleri var:

| Aile | Örnekler |
|---|---|
| Bracketing | Bisection method |
| First-order | Gradient descent, Adam vb. |
| Second-order | Newton-Raphson method, secant method (quasi-Newton) vb. |
| Local descent | Line search |

### 2.9 Newton-Raphson (approximate root finding)

- Newton-Raphson linear ve non-linear denklemleri **yaklaşık** çözmek için kullanılır; en güçlü sayısal root finding yöntemlerinden biri.
- **Kurulum:** $f \in C^2[a,b]$. $p_0 \in [a,b]$, aranan kök $p$'nin bir yaklaşığı olsun; $f'(p_0) \neq 0$ ve $|p - p_0|$ "küçük".

**Türetme:**

1. $f$'nin $p_0$ etrafındaki birinci Taylor polinomu (kalan terimiyle), $x = p$'de:

$$
f(p) = f(p_0) + (p - p_0) f'(p_0) + \frac{(p - p_0)^2}{2} f''(\xi(p))
$$

   - $\xi(p)$, $p$ ile $p_0$ arasında bir nokta.

2. $p$ kök olduğu için $f(p) = 0$:

$$
0 = f(p_0) + (p - p_0) f'(p_0) + \frac{(p - p_0)^2}{2} f''(\xi(p))
$$

3. $|p - p_0|$ küçük → $(p - p_0)^2$ daha da küçük, o terimi at:

$$
0 \approx f(p_0) + (p - p_0) f'(p_0)
\quad\Rightarrow\quad
p \approx p_0 - \frac{f(p_0)}{f'(p_0)} \equiv p_1
$$

4. $p_0$'dan başla ve diziyi üret:

$$
p_n = p_{n-1} - \frac{f(p_{n-1})}{f'(p_{n-1})}, \quad n \ge 1
$$

- **Geometrik sezgi:** $p_{n-1}$'de fonksiyona teğet çiz, teğetin x-eksenini kestiği yer $p_n$. Bunu şöyle düşün: eğri yerine o noktadaki düz cetveli (teğeti) kullanıp "bu cetvel sıfırı nerede keser?" diye soruyorsun, sonra oraya gidip tekrar soruyorsun.
- **Ne zaman durmalı:**

$$
|p_n - p_{n-1}| \le \epsilon
\quad\text{veya}\quad
\frac{|p_n - p_{n-1}|}{|p_n|} \le \epsilon
\quad\text{veya}\quad
|f(p_n)| \le \epsilon
$$

- **Başlangıç değeri nasıl seçilir?** Bisection ile kaba bir aralık bul ya da rastgele; dene, diverge ederse başka bir tane dene.
- **Türev hesaplanamıyorsa?** **Secant method**: iki başlangıç yaklaşığı $p_0$ ve $p_1$ ile başla, türevi iki noktadan geçen doğrunun eğimiyle yaklaşıkla:

$$
p_n = p_{n-1} - \frac{f(p_{n-1})\,(p_{n-1} - p_{n-2})}{f(p_{n-1}) - f(p_{n-2})}, \quad n \ge 2
$$

- **Optimization'a bağlantı:** minimum arıyorsak $f'(\theta) = 0$'ın kökünü arıyoruz. Newton'u $f'$'ye uygula:

$$
\theta_{t} = \theta_{t-1} - \frac{f'(\theta_{t-1})}{f''(\theta_{t-1})}
\qquad\text{çok boyutta:}\qquad
\boldsymbol{\theta}_{t} = \boldsymbol{\theta}_{t-1} - \mathbf{H}^{-1} \nabla f(\boldsymbol{\theta}_{t-1})
$$

  - Hessian'ın burada işe yaradığını görüyorsun. Ama $n$ parametre için $\mathbf{H}$ $n \times n$; milyonlarca parametreli bir network'te bunu saklamak ($O(n^2)$) ve tersini almak ($O(n^3)$) imkânsız. Deep learning'in first-order yöntemlere mecbur olmasının sebebi bu.

```python
def newton(f, df, p0, eps=1e-10, max_iter=50):
    p = p0
    for _ in range(max_iter):
        p_new = p - f(p) / df(p)
        if abs(p_new - p) <= eps:
            return p_new
        p = p_new
    raise RuntimeError("diverge etti ya da yakınsamadı; başka p0 dene")

# sqrt(2): f(x) = x^2 - 2
print(newton(lambda x: x * x - 2, lambda x: 2 * x, p0=1.0))  # 1.41421356...
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

#### Fonksiyon türevlenemiyorsa

- Endişelenme, yine seçenekler var:
  - **Direct** algoritmalar: Powell's method.
  - **Stochastic** algoritmalar: simulated annealing vb.
  - **Population** algoritmaları: genetic algorithms, particle swarm optimization vb.

### 2.10 Gradient descent (steepest descent)

- GD (ve varyantları) neural network optimizasyonunun **de facto** algoritması. Bu kadar seçenek varken neden?
  1. **Efficient:** sadece 1. derece gradient (Hessian yok).
  2. **Scalable:** batch'lerle çalışabilir.
  3. **Adaptable** (momentum, adaptive learning rate gibi eklentilere açık).
  4. **Non-convex** problemlere karşı robust.
  5. Etkinliği **ampirik olarak** kanıtlanmış.

#### Algoritma

- First-order, iteratif bir optimization algoritması: bir başlangıç noktası $\theta^{(0)}$'dan başlar, o noktada $\nabla_\theta f$'yi hesaplar ve **negatif gradient** yönünde ilerler. Pozitif gradient'i takip etseydik maksimuma giderdik (gradient ascent).
- $\eta$: **learning rate** (step size), $T$: iteration sayısı.

```text
1  θ_0'ı rastgele başlat
2  for t = 1 .. T:
       δ_t ← -η ∇_θ f(θ_{t-1})
       θ_t ← θ_{t-1} + δ_t
```

$$
\theta_t = \theta_{t-1} - \eta \nabla_\theta f(\theta_{t-1})
$$

![GD: rastgele başlangıçtan minimuma doğru küçülen adımlar (gradient minimuma yaklaştıkça küçülür)](../../../DL/fig/l02_page038.png)

- Minimuma yaklaştıkça gradient küçülür, adımlar da kendiliğinden küçülür (sabit $\eta$ ile bile).

![Learning rate: çok küçükse yakınsamak uzun sürer; çok büyükse diverge edebilir](../../../DL/fig/l02_p039_0.png)

- Bunu şöyle düşün: karanlıkta merdiven iniyorsun. Adımın çok küçükse aşağı inmen saatler sürer; çok büyükse basamağı atlayıp karşı duvara çarparsın, sonra geri sekip öbür duvara (osilasyon, hatta diverge).

#### Örnek: linear regression + MSE

- Çok sık görülen bir task, bir problem için tanımlanan **loss/cost function**'ı minimize etmek. Yaygın loss: **mean squared error**:

$$
f(\theta) = \frac{1}{m} \sum_{i=1}^m \left( h_\theta(x^{(i)}) - y^{(i)} \right)^2,
\qquad h_\theta(x^{(i)}) = \theta_1 x^{(i)} + \theta_0
$$

- $m$ örnek, $y^{(i)}$ ground truth, $h_\theta$ linear prediction model, $\theta = [\theta_0, \theta_1]$. Soru: $\theta^\star = \arg\min_\theta f(\theta)$.
- **Gradient türetmesi** (chain rule; $e_i = h_\theta(x^{(i)}) - y^{(i)}$):
  - $\frac{\partial e_i}{\partial \theta_0} = 1$, $\frac{\partial e_i}{\partial \theta_1} = x^{(i)}$, $\frac{\partial e_i^2}{\partial \theta} = 2 e_i \frac{\partial e_i}{\partial \theta}$

$$
\nabla_\theta f = \left[ \frac{2}{m} \sum_{i=1}^m \left( h_\theta(x^{(i)}) - y^{(i)} \right),\;
\frac{2}{m} \sum_{i=1}^m \left( h_\theta(x^{(i)}) - y^{(i)} \right) x^{(i)} \right]
$$

- Her iteration'da **tüm dataset** üzerinden toplam alınıyor: yavaş ama güvenilir.
- ($m = 100.000$ için $\nabla_\theta = 0$'ı analitik çözmeyi düşün. Not: linear regression'ın aslında kapalı form çözümü var, normal equation $\theta^\star = (\mathbf{X}^\top\mathbf{X})^{-1}\mathbf{X}^\top\mathbf{y}$; ama $d \times d$ matris tersi büyük feature sayısında pahalı ve non-linear modellerde böyle bir formül yok.)

#### Elle GD: PyTorch tutorial'daki numpy örneği

- Aynı fikir, 3. derece polinomla $\sin(x)$'e fit etmek. Gradient'ler elle, chain rule ile yazılmış:

```python
# Randomly initialize weights
a = np.random.randn()
b = np.random.randn()
c = np.random.randn()
d = np.random.randn()

learning_rate = 1e-6
for t in range(2000):
    # Forward pass: compute predicted y
    # y = a + b x + c x^2 + d x^3
    y_pred = a + b * x + c * x ** 2 + d * x ** 3

    # Compute and print loss
    loss = np.square(y_pred - y).sum()
    if t % 100 == 99:
        print(t, loss)

    # Backprop to compute gradients of a, b, c, d with respect to loss
    grad_y_pred = 2.0 * (y_pred - y)
    grad_a = grad_y_pred.sum()
    grad_b = (grad_y_pred * x).sum()
    grad_c = (grad_y_pred * x ** 2).sum()
    grad_d = (grad_y_pred * x ** 3).sum()

    # Update weights
    a -= learning_rate * grad_a
    b -= learning_rate * grad_b
    c -= learning_rate * grad_c
    d -= learning_rate * grad_d
```

> Kaynak: [Learning PyTorch with Examples — Warm-up: numpy](https://docs.pytorch.org/tutorials/beginner/pytorch_with_examples.html) — pytorch/tutorials, [beginner_source/examples_tensor/polynomial_numpy.py#L23-L51](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/examples_tensor/polynomial_numpy.py#L23-L51)

- `grad_b = (grad_y_pred * x).sum()` satırı yukarıdaki $\frac{2}{m}\sum e_i x^{(i)}$'nin aynısı (burada loss toplam, ortalama değil; o yüzden $1/m$ yok).

### 2.11 Convexity

- GD özellikle **convex** objective'lerde etkilidir.
- **Convex function:** domain'indeki her aralığın orta noktasındaki değeri, uç noktalardaki değerlerin aritmetik ortalamasını aşmayan sürekli fonksiyon. Formal olarak, $f$ $[a,b]$ üzerinde convex'tir eğer her $x_1, x_2 \in [a,b]$ ve her $0 < \lambda < 1$ için:

$$
f(\lambda x_1 + (1 - \lambda) x_2) \le \lambda f(x_1) + (1 - \lambda) f(x_2)
$$

- **Sezgi:** grafik üzerindeki iki noktayı birleştiren kiriş (chord) her zaman grafiğin **üstünde** kalır. Kase şekli.
- Örnekler: $x \ge 0$ için $x^p$ ($p \ge 1$) (ya da tüm $\mathbb{R}$'de $|x|^p$); $x > 0$ için $x \ln x$; $x^2 + xy + y^2$ (Hessian $\begin{bmatrix} 2 & 1 \\ 1 & 2 \end{bmatrix}$, özdeğerleri 1 ve 3, positive definite).
- İki kere türevlenebilir $f$ için pratik test: $f''(x) \ge 0$ (çok boyutta Hessian positive semi-definite) ⇔ convex.

![Convex bir fonksiyon: x^2 + xy + y^2](../../../DL/fig/l02_page043.png)

- Fonksiyonun convex'se şanslısın, çünkü:
  - Her **local minimum** aynı zamanda **global minimum**.
  - Ayrıca **strictly convex** ise ($\le$ yerine $<$), en fazla bir optimal nokta vardır.
  - Bu durumlarda uygun bir learning rate ile GD'nin yakınsaması garanti.
- **GD ne zaman durmalı:**
  - Objective stabilize oldu: $|f(\theta_{t+1}) - f(\theta_t)| < \varepsilon$
  - Gradient norm'u sıfıra yaklaştı: $\|\nabla_\theta f\| < \varepsilon$
  - (Pratikte DL'de: sabit epoch sayısı ya da validation loss'a göre early stopping.)

![Non-convex: birçok local minimum arasında global minimumu nasıl bulacağız? 1 milyon dolarlık soru](../../../DL/fig/l02_p046_0.png)

- Neural network loss'ları **non-convex**. Garantiler gidiyor; ama pratikte GD yine de iyi çözümler buluyor.

### 2.12 Momentum

- GD ile sıkça kullanılan bir teknik: **momentum** $\alpha \in [0, 1)$; update'lere bir tür "hafıza" ekler:

$$
\delta_t = -\eta \nabla_{\theta_{t-1}} f + \alpha\, \delta_{t-1},
\qquad
\theta_t = \theta_{t-1} + \delta_t
$$

- Yani bu adım = şimdiki gradient adımı + önceki adımın $\alpha$ kadarı. Açarsan: $\delta_t = -\eta \sum_{k \ge 0} \alpha^k \nabla f(\theta_{t-1-k})$, geçmiş gradient'lerin exponential ağırlıklı toplamı.
- Genelde yakınsamayı hızlandırır; tipik $\alpha \in [0.8, 0.95]$ (en yaygın 0.9).

![Momentum'suz (kırmızı) dar vadide zikzak çizer; momentum'lu (mavi) zikzaklar sönümlenir ve vadinin yönünde hızlanır](../../../DL/fig/l02_p047_0.png)

- **Sezgi:** dar, uzun bir vadide gradient hep karşı duvara doğru bakar → zikzak. Momentum'da zıt yönlü bileşenler birbirini götürür, aynı yönlü (vadi boyunca) bileşenler birikir.
- Bunu şöyle düşün: tepeden yuvarlanan bir bilye. Bilye her anki eğime göre anında dönmez, hızını korur; küçük çukurlarda takılmadan geçip gider.

![Momentum GD'nin bir dereceye kadar local minimum'lara takılmamasına da yardım eder](../../../DL/fig/l02_p048_0.png)

- PyTorch'ta momentum'lu SGD:

```python
>>> optimizer = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)
>>> optimizer.zero_grad()
>>> loss_fn(model(input), target).backward()
>>> optimizer.step()
```

> Kaynak: [torch.optim.SGD — PyTorch docs](https://docs.pytorch.org/docs/stable/generated/torch.optim.SGD.html) — pytorch/pytorch, [torch/optim/sgd.py#L212-L215](https://github.com/pytorch/pytorch/blob/5d419bd8ef3d7bcfc1016a30359137a8089f54f7/torch/optim/sgd.py#L212-L215)

- Dikkat: PyTorch dokümanına göre implementasyon slayttakinden biraz farklı. PyTorch: $v_{t+1} = \mu v_t + g_{t+1}$, $p_{t+1} = p_t - \text{lr}\cdot v_{t+1}$ (lr, velocity'nin **dışında**). Slayt/Sutskever formu: $v_{t+1} = \mu v_t + \text{lr}\cdot g_{t+1}$, $p_{t+1} = p_t - v_{t+1}$. Sabit lr'de ikisi aynı yörüngeyi verir; lr schedule ile değiştirilince farklılaşır.

### 2.13 Batch'ler, iteration ve epoch

- Dataset büyükse, gradient için **tüm** $m$ örnek üzerinden toplam almak hesaplama açısından çok pahalı.
- Alternatif: gradient'i dataset'in bir **alt kümesiyle** yaklaşıkla. Önce dataset'i **shuffle** et, sonra $b$ boyutlu **mini-batch**'lere böl (çoğu zaman $b = 2^k$, $k \ge 1$; GPU belleğiyle uyumlu).

| $b$ | İsim | Özellik |
|---|---|---|
| $b = m$ | (Batch) GD | Kesin gradient, yavaş, pürüzsüz yol |
| $b = 1$ | Stochastic GD (SGD) | Çok gürültülü, çok hızlı update |
| $1 < b < m$ | Mini-batch GD | Pratikte kullanılan; GPU paralelliği + makul gürültü |

- Not: PyTorch'ta `torch.optim.SGD` adı "stochastic" olsa da aslında hangi batch boyutunu verirsen onunla çalışır; mini-batch'i DataLoader belirler.

**Örnek (iteration ve epoch):**

- 1024 örneklik dataset, batch size 16.
- Tüm dataset'i bir kere göstermek $1024 / 16 = 64$ GD iteration'ı sürer → **1 epoch = 64 iteration**.
- Her iteration, 16 örnek üzerinden hesaplanan gradient'le ağırlıkları **bir kez** günceller.
- Training süresini genelde **epoch** cinsinden ölçeriz.

![GD düz bir yolla, SGD çok zikzaklı, mini-batch GD arada bir yolla minimuma gider](../../../DL/fig/l02_p051_0.png)

- Batch'ler daha hızlı ama optimization'a **gürültü** katar; minimuma yaklaşırken learning rate'i düşürme stratejileri gerekir → **adaptive learning rate** yöntemleri: Adam, Nesterov, RMSprop, Adagrad vb. (Lecture 5'te.)
- Gürültü her zaman kötü değil: keskin local minimum'lardan ve saddle point'lerden kaçmaya yardım eder.

#### PyTorch'ta: DataLoader + optimizer

```python
train_dataloader = DataLoader(training_data, batch_size=64)
test_dataloader = DataLoader(test_data, batch_size=64)
```

> Kaynak: [Optimizing Model Parameters — PyTorch Tutorials](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html) — pytorch/tutorials, [beginner_source/basics/optimization_tutorial.py#L47-L48](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/basics/optimization_tutorial.py#L47-L48)

- Training'de her epoch'ta karıştırmak için `DataLoader(..., shuffle=True)` kullanılır (slayttaki "önce shuffle et" adımı).
- Gradient'i elle yazmak yerine `autograd` + `torch.optim`:

```python
learning_rate = 1e-3
optimizer = torch.optim.RMSprop(model.parameters(), lr=learning_rate)
for t in range(2000):
    # Forward pass: compute predicted y by passing x to the model.
    y_pred = model(xx)

    # Compute and print loss.
    loss = loss_fn(y_pred, y)
    if t % 100 == 99:
        print(t, loss.item())

    # Before the backward pass, use the optimizer object to zero all of the
    # gradients for the variables it will update (which are the learnable
    # weights of the model). This is because by default, gradients are
    # accumulated in buffers( i.e, not overwritten) whenever .backward()
    # is called. Checkout docs of torch.autograd.backward for more details.
    optimizer.zero_grad()

    # Backward pass: compute gradient of the loss with respect to model
    # parameters
    loss.backward()

    # Calling the step function on an Optimizer makes an update to its
    # parameters
    optimizer.step()
```

> Kaynak: [Learning PyTorch with Examples — PyTorch: optim](https://docs.pytorch.org/tutorials/beginner/pytorch_with_examples.html) — pytorch/tutorials, [beginner_source/examples_nn/polynomial_optim.py#L39-L63](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/examples_nn/polynomial_optim.py#L39-L63)

- Döngünün iskeleti hep aynı: **forward → loss → zero_grad → backward → step**.

### Sık yapılan hatalar / sınav tuzakları

- Gradient yönünde değil, **negatif** gradient yönünde gidilir (minimization).
- $\partial f / \partial \theta = 0$ minimum için **gerekli** ama **yeterli değil**: maximum ve saddle point'te de sıfır. Hessian'ın işaretine bak.
- Jacobian'ın shape'i ($m \times n$ mi $n \times m$ mi) convention'a bağlı; sınavda hangi tanım verildiyse onu kullan ve boyut kontrolü yap (chain rule'da çarpılan matrislerin iç boyutları tutmalı).
- $\mathbf{w}^\top\mathbf{A}\mathbf{w}$'nin gradient'i genel durumda $(\mathbf{A}+\mathbf{A}^\top)\mathbf{w}$; $2\mathbf{A}\mathbf{w}$ sadece simetrik $\mathbf{A}$ için.
- Epoch ≠ iteration. 1 epoch = $\lceil m / b \rceil$ iteration.
- Secant method'da $p_1$ ikinci bir başlangıç tahminidir, $f(p_0)$ değil.
- PyTorch'ta gradient'ler **birikir**: her iteration'da `optimizer.zero_grad()` çağırmazsan önceki batch'lerin gradient'leri eklenir.
- Convex'te "global minimum garantisi" var; neural network loss'u non-convex, garanti yok.

### Endüstride

- Neredeyse tüm deep learning eğitimleri mini-batch first-order yöntemlerle yapılır (SGD + momentum, Adam/AdamW).
- Newton / quasi-Newton yöntemleri (L-BFGS: `torch.optim.LBFGS`, `scipy.optimize.minimize`) küçük, deterministik problemlerde (ör. klasik ML, style transfer) hâlâ kullanılır.
- Batch size GPU belleğiyle sınırlanır; daha büyük efektif batch için **gradient accumulation** yapılır (birkaç backward, bir step).
- Gradient'leri elle yazmak yerine autograd; özel bir türev yazdıysan `torch.autograd.gradcheck` ile sayısal kontrol yapılır.

### Pratik

1. $f(\mathbf{x}) = x_1^2 x_2^3$'ün $(1, 2)$'deki gradient'i? → $(2 \cdot 1 \cdot 8,\; 3 \cdot 1 \cdot 4) = (16, 12)$.
2. $g(\mathbf{w}) = \mathbf{a}^\top\mathbf{w}$'nin Hessian'ı? → sıfır matris.
3. $\mathbf{A} = \begin{bmatrix} 1 & 2 \\ 0 & 3 \end{bmatrix}$ için $\nabla_\mathbf{w}(\mathbf{w}^\top\mathbf{A}\mathbf{w})$? → $(\mathbf{A}+\mathbf{A}^\top)\mathbf{w} = \begin{bmatrix} 2 & 2 \\ 2 & 6 \end{bmatrix}\mathbf{w}$; Hessian $\begin{bmatrix} 2 & 2 \\ 2 & 6 \end{bmatrix}$.
4. 1024 örnek, batch size 16 → epoch başına kaç update? → 64. 10 epoch → 640 update.
5. $f(x) = x^2 - 2$, $p_0 = 1$ ile bir Newton adımı? → $p_1 = 1 - (-1)/2 = 1.5$; bir sonraki $1.5 - 0.25/3 \approx 1.4167$.

### Kaynaklar

- Deisenroth, M. P., Faisal, A. A., Ong, C. S. (2020). *Mathematics for Machine Learning*. Cambridge University Press. [mml-book.github.io](https://mml-book.github.io/) — Bölüm 5 (Vector Calculus), Bölüm 7 (Continuous Optimization).
- Zhang et al. *Dive into Deep Learning*, Bölüm 12 (Optimization Algorithms): [d2l.ai/chapter_optimization](https://d2l.ai/chapter_optimization/index.html)
- Goodfellow, Bengio, Courville (2016). *Deep Learning*, Bölüm 4 (Numerical Computation) ve 8 (Optimization for Training Deep Models). [deeplearningbook.org](https://www.deeplearningbook.org/)
- Sutskever, I., Martens, J., Dahl, G., Hinton, G. (2013). On the importance of initialization and momentum in deep learning. *ICML 2013*. [PMLR 28](https://proceedings.mlr.press/v28/sutskever13.html)
- Petersen, K. B., Pedersen, M. S. *The Matrix Cookbook* (matrix calculus identity'leri). [math.uwaterloo.ca/~hwolkowi/matrixcookbook.pdf](https://www.math.uwaterloo.ca/~hwolkowi/matrixcookbook.pdf)
