---
course: ML
course_title: "Machine Learning (CS 412)"
title: "Week 5 — Regression"
language: tr
source: ML/05_week5_regression.md
covers:
  - "Curve fitting yöntemleri: linear, quadratic, logarithmic, exponential, LOESS, logistic, piecewise, ridge"
  - "Simple / multiple / polynomial regression ve matris formu $\\mathbf{y} = X\\boldsymbol\\beta + \\boldsymbol\\varepsilon$"
  - "OLS estimator'ının türetilmesi (normal equations, $\\beta_0$ ve $\\beta_1$ kapalı formu)"
  - "Overfitting, Ridge (L2) / Lasso (L1) regularization ve $\\lambda$'nın etkisi; bias–variance tradeoff"
  - "Logistic regression (sigmoid, log-odds), korelasyon ve t-test, SST / SSE / SSR ve $R^2$"
sections:
  - {line: 46, title: "Curve Fitting Methods"}
  - {line: 59, title: "1. Simple Linear Regression"}
  - {line: 70, title: "2. Multiple Linear Regression"}
  - {line: 81, title: "3. Polynomial Regression"}
  - {line: 93, title: "4. Logistic Regression (kısa giriş)"}
  - {line: 104, title: "Matris Formu"}
  - {line: 150, title: "Derivation of the OLS Estimator"}
  - {line: 273, title: "Polynomial Regression"}
  - {line: 295, title: "Over Fitting"}
  - {line: 350, title: "Regularization"}
  - {line: 419, title: "Bias – Variance Illustration"}
  - {line: 436, title: "Bias – Variance with Regularization"}
  - {line: 452, title: "The Bias Variance Tradeoff"}
  - {line: 458, title: "Logistic Regression"}
  - {line: 497, title: "Correlation"}
  - {line: 525, title: "SST, SSE, and SSR"}
  - {line: 533, title: "$R^2$ ve Açıklanan Varyasyon"}
  - {line: 545, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 555, title: "Endüstride"}
  - {line: 561, title: "Kaynaklar"}
---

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

![El notu: iki noktadan doğru denklemi](../../../ML/fig/image79.png)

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

![El notu: OLS türetmesi (notta transpose "+" ile yazılmış)](../../../ML/fig/image80.png)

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

![Aynı 10 noktaya M = 0, 1, 3, 9 dereceli polinom fit'leri (kırmızı); yeşil eğri veriyi üreten gerçek fonksiyon sin(2πx).](../../../ML/fig/book_prml_fig1_4.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 1.4 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figürde $M = 0$ ve $M = 1$ underfit (sabit / doğru, sinüsü yakalayamıyor), $M = 3$ gerçek fonksiyona çok yakın, $M = 9$ ise 10 noktanın hepsinden geçiyor ama aralarda çılgınca salınıyor — yukarıdaki "$M = 9$" örneğinin ta kendisi.

![Polinom derecesi M'ye göre training ve test RMS error.](../../../ML/fig/book_prml_fig1_5.png)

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

![Lasso (sol) ve Ridge (sağ) için tahmin geometrisi: kırmızı elipsler error contour'ları, mavi bölgeler constraint bölgesi.](../../../ML/fig/book_esl_fig3_11.png)

> Figür: Hastie, Tibshirani & Friedman (2009), *The Elements of Statistical Learning*, 2nd ed., Figure 3.11 — [açık erişim (yazarların sitesi)](https://hastie.su.domains/ElemStatLearn/)

Figür, tablodaki "Lasso tam sıfır yapar, Ridge yapmaz" satırının nedenini gösteriyor. Regularized çözüm, OLS çözümü $\hat\beta$ etrafındaki error elipslerinin constraint bölgesine ilk değdiği nokta. Lasso'nun bölgesi $|\beta_1| + |\beta_2| \le t$ bir elmas: köşeleri eksenlerin üzerinde olduğu için elips çoğu zaman bir köşeye değer ve orada $\beta_1 = 0$ olur. Ridge'in bölgesi $\beta_1^2 + \beta_2^2 \le t^2$ bir daire: köşesi yok, temas noktasında katsayılar küçülür ama genelde sıfır olmaz.

![Regularization: ln λ = −∞, ln λ = −18, ln λ = 0 (M = 9)](../../../ML/fig/image88.png)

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

![Üç farklı ln λ için: solda 20 ayrı veri setine yapılan fit'ler, sağda 100 fit'in ortalaması (kırmızı) ve gerçek fonksiyon (yeşil).](../../../ML/fig/book_prml_fig3_5.png)

> Figür: Bishop (2006), *Pattern Recognition and Machine Learning*, Figure 3.5 — [Microsoft Research açık PDF](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)

Figür yukarıdaki üç maddenin görseli (her veri seti $N = 25$ nokta, model 24 Gaussian basis function). Üst satır ($\ln\lambda = 2.6$): sol paneldeki fit'ler birbirine çok benziyor (low variance) ama sağdaki ortalama sinüsten uzak (high bias). Alt satır ($\ln\lambda = -2.4$): ortalama sinüse neredeyse oturuyor (low bias) ama tek tek fit'ler çok dağınık (high variance). Orta satır ($\ln\lambda = -0.31$) dengeyi gösteriyor.

### The Bias Variance Tradeoff

![(bias)², variance, toplamları ve test error vs ln λ](../../../ML/fig/image89.png)

The minimum value of $(\text{bias})^2 + \text{variance}$ is around $\ln\lambda \approx -0.31$ in this plot. This is close to the value that gives the minimum error on the test data.

### Logistic Regression

- **S-curve:** Logistic regression applies a logistic (sigmoid) function, which ensures that the predicted values are always between 0 and 1.
- **Better fit for binary outcomes:** The S-curve transforms predictions into probabilities that can be interpreted as belonging to class 0 or 1 (linear regression ise 0–1 aralığının dışına taşar).

![Logistic regression S-curve](../../../ML/fig/image90.png)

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

![t-test örneği: r = 0.886, n = 8](../../../ML/fig/image94.png)

- **Örnek:** $r = 0.886$, $n = 8$ → $t = \dfrac{0.886}{\sqrt{(1-0.886^2)/6}} \approx 4.68$.
- $\text{df} = 6$, $\alpha = 0.05$ (iki taraflı, her kuyruk $0.025$) → kritik değer $t_{0.025} = \pm 2.4469$.
- $4.68 > 2.4469$ → **Reject $H_0$**: %5 anlamlılık düzeyinde doğrusal ilişki olduğuna dair kanıt var.

### SST, SSE, and SSR

![SST, SSE, SSR geometrisi](../../../ML/fig/image95.png)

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
