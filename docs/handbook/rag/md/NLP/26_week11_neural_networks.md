---
course: NLP
course_title: "Natural Language Processing"
title: "Week 11 — Neural Networks"
language: tr
source: NLP/26_week11_neural_networks.md
covers:
  - "Neural unit: weighted sum + bias + non-linear activation; logistic regression ile ilişkisi ve sayısal örnek."
  - "Activation function'lar (sigmoid, tanh, ReLU) ve vanishing gradient problemi."
  - "XOR problemi, perceptron'lar ve çözüm olarak hidden layer (representation learning)."
  - "Feedforward network'ler: 1- ve 2-layer, sigmoid / softmax output; sentiment analysis ve embedding'lerle sınıflandırma."
  - "Neural language model (sliding window) ve eğitim sezgisi (forward/backward, cross-entropy, gradient descent)."
  - "PyTorch ile activation/softmax, feedforward n-gram LM ve XOR kodu."
sections:
  - {line: 44, title: "Neurons — biyolojik ve yapay"}
  - {line: 56, title: "Neural unit"}
  - {line: 110, title: "Non-linear activation functions"}
  - {line: 151, title: "The XOR problem"}
  - {line: 228, title: "Feedforward neural networks"}
  - {line: 273, title: "Feedforward networks — use cases"}
  - {line: 351, title: "Language models with NNs"}
  - {line: 442, title: "Training neural nets"}
  - {line: 464, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 474, title: "Endüstride"}
  - {line: 481, title: "Pratik"}
  - {line: 493, title: "Kaynaklar"}
---

## Week 11 — Neural Networks

**Bu bölümde:**

- Neural unit: weighted sum + bias + non-linear activation; logistic regression ile ilişkisi ve sayısal örnek.
- Activation function'lar (sigmoid, tanh, ReLU) ve vanishing gradient problemi.
- XOR problemi, perceptron'lar ve çözüm olarak hidden layer (representation learning).
- Feedforward network'ler: 1- ve 2-layer, sigmoid / softmax output; sentiment analysis ve embedding'lerle sınıflandırma.
- Neural language model (sliding window) ve eğitim sezgisi (forward/backward, cross-entropy, gradient descent).
- PyTorch ile activation/softmax, feedforward n-gram LM ve XOR kodu.

> Bu hafta için öğrencinin kendi notu yok; içerik Week 11 slaytlarından (J&M Chapter 6 "Neural Networks" figürleri) yazıldı.

**Learning goals (Week 11):** (1) Explain neural units, (2) describe feedforward neural networks, (3) calculate output from given input for single layer neural networks, (4) describe transformer blocks, (5) calculate attention for a single attention head. (4–5 bir sonraki parçada.)

### Neurons — biyolojik ve yapay

- İsim biyolojik nöronlardan geliyor (dendrite → hücre gövdesi → axon). Ama modern neural network'ler biyolojik modelden çok **basit bir matematiksel birim**in tekrar tekrar bağlanmasıdır.
- **Neural network unit:**
    - Neural network'lerin yapı taşı.
    - Girdi olarak **reel sayılar** alır.
    - Üzerlerinde **weights**, **bias** ve bir **non-linear transform** ile hesap yapar.
    - Bir **output** üretir.
- **Neural networks:** neural unit'leri birbirine bağlayarak kurulur.
    - **Feedforward networks:** bir katmandan sonrakine iteratif hesap.
    - Çok sayıda katman → **deep learning**.

### Neural unit

Bir neural unit'in yaptığı iki adım:

1. Girdilerin **weighted sum**'ı + bias:

$$
z = b + \sum_{i} w_i x_i = \mathbf{w} \cdot \mathbf{x} + b
$$

2. Non-linear **activation function** $f$:

$$
y = a = f(z)
$$

- $a$: unit'in **activation** değeri; $y$: output. Tek unit olduğu için $y = a$.

Şema (slayt 6/14): girdiler $x_1, x_2, x_3$ ve bias girişi $+1$ → ağırlıklar $w_1, w_2, w_3$ ve $b$ → **weighted sum** $\sum \to z$ → **non-linear activation** $\sigma$ → activation $a$ → **output** $y$.

| Input layer | Weights | Weighted sum | Activation | Output |
|---|---|---|---|---|
| $x_1, x_2, x_3$, $+1$ | $w_1, w_2, w_3$, $b$ | $z = \sum_i w_i x_i + b$ | $a = \sigma(z)$ | $y = a$ |

#### Logistic regression — hatırlatma

- Logistic regression sınıflandırma formülü: $P(y = 1 \mid x) = \sigma(\mathbf{w} \cdot \mathbf{x} + b)$.
- Tanıdık geldi, değil mi? **Aynı formül.** Week 5'te LR'nin neural network'lerin temeli olduğunu söylemiştik: sigmoid activation'lı **tek bir neural unit = binary logistic regression**.

#### Sigmoid

$$
y = \sigma(z) = \frac{1}{1 + e^{-z}}
$$

- Çıktı 0 ile 1 arasında; **differentiable**. LR'de kullandığımız fonksiyon.
- Neural unit'in son hâli:

$$
y = \sigma(\mathbf{w} \cdot \mathbf{x} + b) = \frac{1}{1 + \exp(-(\mathbf{w} \cdot \mathbf{x} + b))}
$$

#### Example

- Neural unit: $\mathbf{w} = [0.2, 0.3, 0.9]$, $b = 0.5$; input $\mathbf{x} = [0.5, 0.6, 0.1]$. $y = ?$

$$
z = \mathbf{w} \cdot \mathbf{x} + b = (0.2 \cdot 0.5 + 0.3 \cdot 0.6 + 0.9 \cdot 0.1) + 0.5 = 0.37 + 0.5 = 0.87
$$

$$
y = \sigma(0.87) = \frac{1}{1 + e^{-0.87}} \approx 0.70
$$

### Non-linear activation functions

| Fonksiyon | Formül | Aralık | Not |
|---|---|---|---|
| **Sigmoid** | $\sigma(z) = \frac{1}{1 + e^{-z}}$ | $(0, 1)$ | LR'den; output'ta binary olasılık |
| **tanh** | $\tanh(z) = \frac{e^{z} - e^{-z}}{e^{z} + e^{-z}}$ | $(-1, 1)$ | Smoothly differentiable; değerleri ortalamaya (0) çeker |
| **ReLU** (Rectified Linear Unit) | $\text{ReLU}(z) = \max(z, 0)$ | $[0, \infty)$ | **En yaygın**, en basit |

- tanh ve ReLU, hidden layer'larda sigmoid'den **daha yaygın**.
- ReLU: $z$ pozitifse $z$'yi al, değilse 0.

#### Vanishing gradient problem

- Sigmoid ve tanh, büyük $|z|$ değerlerinde **saturate** olur: $y$ 1'e (ya da 0/−1'e) çok yakın, **türevi ≈ 0**.
- Türev 0 → **gradient 0** → güncelleme adımları çok küçük → öğrenme durur. Buna **vanishing gradient problem** denir (derin ağlarda katmanlar boyunca çarpıldıkça daha da büyür).
- **ReLU lineere daha yakın:** pozitif $z$ için türev 1 → vanishing gradient problemi yok. (Negatif bölgede türev 0 → "dead ReLU" olabilir; Leaky ReLU/GELU bu yüzden var.)

PyTorch tutorial'ından non-linearity ve softmax örnekleri:

```python
# In pytorch, most non-linearities are in torch.functional (we have it imported as F)
# Note that non-linearites typically don't have parameters like affine maps do.
# That is, they don't have weights that are updated during training.
data = torch.randn(2, 2)
print(data)
print(F.relu(data))
```

```python
# Softmax is also in torch.nn.functional
data = torch.randn(5)
print(data)
print(F.softmax(data, dim=0))
print(F.softmax(data, dim=0).sum())  # Sums to 1 because it is a distribution!
print(F.log_softmax(data, dim=0))  # theres also log_softmax
```

> Kaynak: [Deep Learning with PyTorch — PyTorch Tutorials](https://docs.pytorch.org/tutorials/beginner/nlp/deep_learning_tutorial.html) — [pytorch/tutorials, beginner_source/nlp/deep_learning_tutorial.py, L92-L97 ve L122-L127](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/nlp/deep_learning_tutorial.py#L92-L127)

- Aynı tutorial'ın notu: sigmoid'in türevi $\sigma'(x) = \sigma(x)(1 - \sigma(x))$; $|x|$ büyüdükçe gradient hızla kaybolduğu için pratikte hidden layer'larda tanh/ReLU tercih ediliyor. Ayrıca non-linearity olmadan affine katmanları üst üste koymak işe yaramaz: $f(g(x)) = A(Cx + d) + b = ACx + (Ad + b)$ yine tek bir affine map.

### The XOR problem

- Neural network'ler güçlüdür çünkü **tek unit'leri birleştirir**; tek unit'in hesaplayamadığı şeyler için **multi-layer** network'ler gerekir.
- **Minsky & Papert (1969):** tek bir neural unit (perceptron), girdilerinin basit bir **XOR**'unu hesaplayamaz.

| $x_1$ | $x_2$ | AND | OR | XOR |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 | 1 |
| 1 | 0 | 0 | 1 | 1 |
| 1 | 1 | 1 | 1 | 0 |

#### Perceptrons

- Çok basit bir neural unit:
    - **Binary output** (0 ya da 1).
    - **Non-linear activation function yok** (sadece eşik):

$$
y = \begin{cases} 0, & \text{if } \mathbf{w} \cdot \mathbf{x} + b \le 0 \\ 1, & \text{if } \mathbf{w} \cdot \mathbf{x} + b > 0 \end{cases}
$$

- **AND:** $w_1 = 1, w_2 = 1, b = -1$ → sadece (1,1)'de $z = 1 > 0$.
- **OR:** $w_1 = 1, w_2 = 1, b = 0$ → (0,0) hariç hepsinde $z > 0$.
- **XOR'u yakalamaya çalış!** → Mümkün değil.

#### Not possible to capture XOR!

- Perceptron'lar **linear classifier**'dır.
- 2 boyutlu input için $\mathbf{w} \cdot \mathbf{x} + b = 0$ bir **doğrudur** ve **decision boundary** görevi görür.
- AND ve OR'da pozitif ve negatif noktaları ayıran bir doğru çizilebilir; **XOR linearly separable değildir** — (0,1) ve (1,0) bir tarafta, (0,0) ve (1,1) diğer tarafta kalacak tek bir doğru yok.

#### Solution to the XOR problem

- XOR, **katmanlı bir unit network**'ü ile hesaplanabilir (Goodfellow et al., 2016; J&M Figure 6.6):
    - $h_1 = \text{ReLU}(x_1 + x_2 + 0)$
    - $h_2 = \text{ReLU}(x_1 + x_2 - 1)$
    - $y_1 = 1 \cdot h_1 - 2 \cdot h_2 + 0$

| $x_1, x_2$ | $h_1$ | $h_2$ | $y_1 = h_1 - 2h_2$ |
|---|---|---|---|
| 0, 0 | 0 | 0 | **0** |
| 0, 1 | 1 | 0 | **1** |
| 1, 0 | 1 | 0 | **1** |
| 1, 1 | 2 | 1 | **0** |

#### The hidden representation

- Hidden layer girdi uzayını yeni bir uzaya dönüştürür: orijinal $x$ uzayında (0,1) ve (1,0) noktaları $h$ uzayında **aynı noktaya** $(1, 0)$ düşer; (0,0) → (0,0), (1,1) → (2,1). Yeni **$h$ uzayında XOR linearly separable** olur.
- Gerçek ağlarda ağırlıklar elle verilmez; **error backpropagation** ile öğrenilir.
- Hidden layer'lar **faydalı temsiller (representations) oluşturmayı öğrenir** — neural network'lerin **kilit avantajı**.

XOR'u PyTorch ile öğrenmek:

```python
import torch
import torch.nn as nn

X = torch.tensor([[0., 0.], [0., 1.], [1., 0.], [1., 1.]])
y = torch.tensor([[0.], [1.], [1.], [0.]])

model = nn.Sequential(nn.Linear(2, 2), nn.ReLU(), nn.Linear(2, 1))   # 2-layer FFN
loss_fn = nn.BCEWithLogitsLoss()               # sigmoid + binary cross-entropy
opt = torch.optim.Adam(model.parameters(), lr=0.05)

torch.manual_seed(0)
for step in range(2000):
    opt.zero_grad()
    loss = loss_fn(model(X), y)                # forward pass
    loss.backward()                            # backward pass (backprop)
    opt.step()                                 # gradient descent update

print(torch.sigmoid(model(X)).round().squeeze())   # hedef: tensor([0., 1., 1., 0.])
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. 2 hidden unit ile bazı başlangıçlarda dead-ReLU yüzünden takılabilir; `nn.Linear(2, 4)` daha güvenilir.

### Feedforward neural networks

- Tarihsel adı **multi-layer perceptrons (MLPs)** (ama modern unit'ler perceptron değil, non-linear activation'lı).
- **Döngü yok**: çıktılar geri beslenmez, sadece ileri (forward) akar.
- **Input**, **hidden** ve **output** unit'leri.

#### Binary logistic regression as a 1-layer network

- Input layer: vektör $\mathbf{x} = [x_1, \dots, x_n]$, bias için $+1$ girişi.
- Output layer: tek bir $\sigma$ node'u; $y$ skaler.

$$
y = \sigma(\mathbf{w} \cdot \mathbf{x} + b)
$$

#### Two-layer network with scalar output

$$
\mathbf{h} = \sigma(W\mathbf{x} + \mathbf{b}) \qquad z = U\mathbf{h} \qquad y = \sigma(z)
$$

- $W$: input → hidden ağırlık matrisi; $W_{ji}$ = input unit $i$'den hidden unit $j$'ye ağırlık. Hidden activation sigmoid yerine **ReLU veya tanh** olabilir.
- $U$: hidden → output ağırlıkları.
- Final output reel bir sayı olabilir; ama genelde hedef **sınıflandırma**:
    - Tek output node → **binary** görev (ör. sentiment): $y$ = pozitif sentiment olasılığı.
    - **Multinomial** sınıflandırma (ör. POS tag'leri): **daha fazla output node** ekle, **softmax** ile olasılık hesapla, en yüksek olasılığı al.

#### Softmax — generalization of sigmoid

$k$ boyutlu bir $\mathbf{z}$ vektörü için:

$$
\text{softmax}(z_i) = \frac{\exp(z_i)}{\sum_{j=1}^{k} \exp(z_j)} \qquad 1 \le i \le k
$$

- Output'u olasılık dağılımına çevirir (her eleman $\ge 0$, toplam 1); multinomial LR'de kullanılan fonksiyon.

#### Two-layer network with softmax output

$$
\mathbf{h} = \sigma(W\mathbf{x} + \mathbf{b}) \qquad \mathbf{z} = U\mathbf{h} \qquad \hat{\mathbf{y}} = \text{softmax}(\mathbf{z})
$$

- Artık $\hat{\mathbf{y}}$ bir **vektör** (her sınıf için bir olasılık).

### Feedforward networks — use cases

#### Sentiment analysis with NNs

- Ders boyunca yaptığımız sentiment analysis görevi; tıpkı LR'deki gibi:
    - **Input layer:** LR'de kullandığımız (el yapımı) feature'lar.
    - **Output layer:** 0 ya da 1.

| Var | Definition |
|---|---|
| $x_1$ | count(positive lexicon words $\in$ doc) |
| $x_2$ | count(negative lexicon words $\in$ doc) |
| $x_3$ | 1 if *"no"* $\in$ doc, 0 otherwise |
| $x_4$ | count(1st and 2nd person pronouns $\in$ doc) |
| $x_5$ | 1 if *"!"* $\in$ doc, 0 otherwise |
| $x_6$ | $\log$(word count of doc) |

- **Simple classification NN:** LR'ye bir **hidden layer** ekleyerek feature'lar arasındaki **non-linear etkileşimleri** temsil et (LR: $f_1..f_n \to W \to y$; 2-layer FFN: $f_1..f_n \to W \to h \to U \to y$).

#### Representation learning

- Feature'ları **elle seçmek** yerine deep learning ile **veriden öğren**.
- **Asıl avantaj bu!**
- Embedding'ler gibi **öğrenilmiş temsilleri** kullan.

#### NN classification — embeddings as features

![Embedding'lerle sentiment sınıflandırma: *The dessert is* → E (embedding) → projection layer (3d) → W → hidden layer → U → sigmoid output — J&M Figure 6.11](../../../NLP/fig/nlpB_nn_sentiment_emb.png)

- Her kelime için embedding $E$'den alınır, **concatenate** edilir (3 kelime → $3d$ boyutlu projection layer), sonra hidden layer ve sigmoid output.
- (Figürde $U$'nun boyutu $|V| \times d_h$ yazıyor; tek sigmoid output için aslında $1 \times d_h$.)

#### Challenge — texts in different sizes

- Önceki temsil metinlerin **3 kelime** olduğunu varsayıyor — gerçekçi değil.
- Çözüm seçenekleri:
    - Input uzunluğunu **en uzun metin** kadar yap:
        - Daha kısa eğitim verisi → **sıfır embedding** ile doldur (padding).
        - Daha uzun test verisi → **kes** (truncate).
    - Tek bir **"sentence embedding"** oluştur:
        - Tüm kelime embedding'lerinin **ortalaması** (mean pooling) — geçen haftaki egzersizde yaptığımız gibi.
        - Kelime embedding'lerinin **element-wise max**'ı (max pooling).

$$
\mathbf{x}_{\text{mean}} = \frac{1}{n} \sum_{i=1}^{n} \mathbf{e}(w_i)
$$

PyTorch tutorial'ından bag-of-words sınıflandırıcı (1-layer, LR'nin neural karşılığı):

```python
class BoWClassifier(nn.Module):  # inheriting from nn.Module!

    def __init__(self, num_labels, vocab_size):
        # calls the init function of nn.Module.  Dont get confused by syntax,
        # just always do it in an nn.Module
        super(BoWClassifier, self).__init__()

        # Define the parameters that you will need.  In this case, we need A and b,
        # the parameters of the affine mapping.
        # Torch defines nn.Linear(), which provides the affine map.
        # Make sure you understand why the input dimension is vocab_size
        # and the output is num_labels!
        self.linear = nn.Linear(vocab_size, num_labels)

        # NOTE! The non-linearity log softmax does not have parameters! So we don't need
        # to worry about that here

    def forward(self, bow_vec):
        # Pass the input through the linear layer,
        # then pass that through log_softmax.
        # Many non-linearities and other functions are in torch.nn.functional
        return F.log_softmax(self.linear(bow_vec), dim=1)
```

> Kaynak: [Deep Learning with PyTorch — PyTorch Tutorials](https://docs.pytorch.org/tutorials/beginner/nlp/deep_learning_tutorial.html) — [pytorch/tutorials, beginner_source/nlp/deep_learning_tutorial.py, L259-L280](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/nlp/deep_learning_tutorial.py#L259-L280)

- Bunu 2-layer yapmak için `nn.Linear(vocab_size, hidden)` → `F.relu` → `nn.Linear(hidden, num_labels)` yeterli.

### Language models with NNs

- **Language modeling:** bir sonraki kelimeyi tahmin et.
- N-gram language model'leri Week 4'te gördük; **NN LM'ler çok daha iyi!**
- Kronoloji: RNN'ler (**LSTM**'ler) uzun süre state-of-the-art'tı; **şimdi state-of-the-art Transformer'lar**. Ama **feedforward LM'ler de** gayet iyi iş çıkarabilir (Bengio et al., 2003).

#### Neural language models

- **Görev:** önceki kelimeler $w_{t-1}, w_{t-2}, w_{t-3}, \dots$ verildiğinde sonraki kelime $w_t$'yi tahmin et.
- **Problem:** artık **keyfi uzunlukta dizilerle** uğraşıyoruz.
- **Çözüm:** sabit uzunlukta **sliding window** (n-gram gibi, ama sayım yerine embedding + network).

![Feedforward neural LM: *for all the* (3 önceki kelime) → embedding'ler E → projection layer (3d×1) → W → hidden layer ($d_h$) → U → softmax output ($|V|$ olasılık) — J&M Figure 6.13](../../../NLP/fig/nlpB_neural_lm.png)

$$
\begin{aligned}
\mathbf{e} &= [E\mathbf{x}_{t-3};\ E\mathbf{x}_{t-2};\ E\mathbf{x}_{t-1}] \\
\mathbf{h} &= \sigma(W\mathbf{e} + \mathbf{b}) \\
\mathbf{z} &= U\mathbf{h} \\
\hat{\mathbf{y}} &= \text{softmax}(\mathbf{z}) \in \mathbb{R}^{|V|}
\end{aligned}
$$

- $\hat{y}_i = P(w_t = i \mid w_{t-3}, w_{t-2}, w_{t-1})$. Boyutlar: $E$: $d \times |V|$, $W$: $d_h \times 3d$, $U$: $|V| \times d_h$.
- N-gram'a göre avantajı: benzer kelimeler benzer embedding'lere sahip olduğu için **genelleme** yapar (*cat* için görülen bağlam *dog*'a da yardımcı olur); smoothing'e ihtiyaç azalır.

![Bengio et al. (2003)'nın orijinal neural LM'i: önceki n−1 kelimenin index'i paylaşılan C matrisinden embedding'e çevriliyor, tanh hidden layer'dan geçip softmax ile P(w_t = i | context) üretiliyor; kesikli oklar embedding'lerden softmax'a doğrudan bağlantılar.](../../../NLP/fig/nlpB_paper_bengio2003_fig1.png)

> Figür: Bengio et al. (2003), *A Neural Probabilistic Language Model*, Figure 1 — [JMLR 3:1137–1155](https://www.jmlr.org/papers/v3/bengio03a.html)

- Yukarıdaki J&M figürü bu mimarinin sadeleştirilmiş hâli. Orijinalde iki fark var: (1) **Matrix C** (bizim $E$) tüm pozisyonlarda **paylaşılıyor** ("shared parameters across words") — embedding fikrinin doğduğu yer burası; (2) kesikli yeşil oklar, embedding'lerden softmax'a giden opsiyonel **doğrudan (skip) bağlantılar**. Figürdeki "most computation here" notu, $|V|$ boyutlu softmax'ın en pahalı adım olduğunu hatırlatıyor.

PyTorch tutorial'ındaki n-gram neural LM (tam olarak bu mimari; `CONTEXT_SIZE = 2`, `EMBEDDING_DIM = 10`, eğitim verisi Shakespeare'in 2. Sonesi):

```python
class NGramLanguageModeler(nn.Module):

    def __init__(self, vocab_size, embedding_dim, context_size):
        super(NGramLanguageModeler, self).__init__()
        self.embeddings = nn.Embedding(vocab_size, embedding_dim)
        self.linear1 = nn.Linear(context_size * embedding_dim, 128)
        self.linear2 = nn.Linear(128, vocab_size)

    def forward(self, inputs):
        embeds = self.embeddings(inputs).view((1, -1))
        out = F.relu(self.linear1(embeds))
        out = self.linear2(out)
        log_probs = F.log_softmax(out, dim=1)
        return log_probs


losses = []
loss_function = nn.NLLLoss()
model = NGramLanguageModeler(len(vocab), EMBEDDING_DIM, CONTEXT_SIZE)
optimizer = optim.SGD(model.parameters(), lr=0.001)

for epoch in range(10):
    total_loss = 0
    for context, target in ngrams:

        # Step 1. Prepare the inputs to be passed to the model (i.e, turn the words
        # into integer indices and wrap them in tensors)
        context_idxs = torch.tensor([word_to_ix[w] for w in context], dtype=torch.long)

        # Step 2. Recall that torch *accumulates* gradients. Before passing in a
        # new instance, you need to zero out the gradients from the old
        # instance
        model.zero_grad()

        # Step 3. Run the forward pass, getting log probabilities over next
        # words
        log_probs = model(context_idxs)

        # Step 4. Compute your loss function. (Again, Torch wants the target
        # word wrapped in a tensor)
        loss = loss_function(log_probs, torch.tensor([word_to_ix[target]], dtype=torch.long))

        # Step 5. Do the backward pass and update the gradient
        loss.backward()
        optimizer.step()

        # Get the Python number from a 1-element Tensor by calling tensor.item()
        total_loss += loss.item()
    losses.append(total_loss)
print(losses)  # The loss decreased every iteration over the training data!
```

> Kaynak: [Word Embeddings: Encoding Lexical Semantics — PyTorch Tutorials](https://docs.pytorch.org/tutorials/beginner/nlp/word_embeddings_tutorial.html) — [pytorch/tutorials, beginner_source/nlp/word_embeddings_tutorial.py, L226-L275](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/nlp/word_embeddings_tutorial.py#L226-L275)

- `nn.Embedding` = $E$ matrisi; `.view((1, -1))` = embedding'leri concatenate (projection layer); `linear1` = $W$; `linear2` = $U$; `log_softmax` + `NLLLoss` = cross-entropy. Eğitim sonunda `model.embeddings.weight` öğrenilmiş **word embedding**'lerdir — embedding'ler LM eğitiminin yan ürünü.

### Training neural nets

#### Intuition: training a 2-layer network

- Her training instance için **iki faz**:
    - **Forward pass:** input'tan output'a hesapla → sistem çıktısı $\hat{y}$; gerçek cevap $y$ ile karşılaştır → **loss** $L(\hat{y}, y)$.
    - **Backward pass:** loss'un her ağırlığa göre türevini hesapla ve her katmandaki ağırlıkları güncelle → **backpropagation** (Rumelhart, Hinton & Williams, 1986).
- **Loss function:** cross-entropy loss (LR'deki gibi):

$$
L_{CE}(\hat{\mathbf{y}}, \mathbf{y}) = -\sum_{k=1}^{K} y_k \log \hat{y}_k = -\log \hat{y}_c \qquad (c = \text{doğru sınıf})
$$

- **Weight update:** gradient descent:

$$
\theta^{t+1} = \theta^{t} - \eta\, \nabla_{\theta} L(f(x; \theta), y)
$$

- Backprop aslında **chain rule**'un hesaplama grafı üzerinde sondan başa uygulanmasıdır; PyTorch'ta `loss.backward()` bunu otomatik yapar (autograd).
- Slayttaki not: 2024 Fizik Nobel Ödülü, machine learning'in temellerine katkıları için Geoffrey Hinton'a (John Hopfield ile birlikte) verildi — kısmen 1986 backpropagation makalesi.

### Sık yapılan hatalar / sınav tuzakları

- Hesap sorusu: önce $z = \mathbf{w} \cdot \mathbf{x} + b$, **sonra** activation. Bias'ı unutma ($0.37 + 0.5$).
- Sigmoid'li tek unit = **logistic regression**; perceptron'da ise sigmoid yok, sadece eşik.
- **XOR linearly separable değil** → tek katman çözemez; bir hidden layer yeter.
- Non-linearity olmadan çok katman = tek katman (affine bileşimi affine).
- Vanishing gradient: sigmoid/tanh **saturate** olduğunda türev ≈ 0; ReLU'da pozitif bölgede türev 1.
- Softmax output'u **olasılık dağılımı** (toplam 1); sigmoid tek bir olasılık.
- Feedforward LM **sabit pencere** kullanır (n-gram gibi Markov varsayımı) ama **sayım değil embedding** ile genelleme yapar.

### Endüstride

- Feedforward katmanlar (MLP) her Transformer bloğunun içinde (FFN) duruyor; tek başına MLP'ler tabular veri, embedding üzerinde sınıflandırma kafaları (classification head) ve recommendation sistemlerinde yaygın.
- Pratikte metin sınıflandırma için çoğunlukla: hazır **sentence embedding** (ör. `sentence-transformers`) + LR/MLP, ya da doğrudan bir Transformer'ı fine-tune etmek.
- Araçlar: **PyTorch** (`nn.Module`, `nn.Linear`, autograd), JAX/Flax, Keras; deney takibi için Weights & Biases / MLflow.
- Activation tercihleri: modern LLM'lerde ReLU yerine **GELU** / **SwiGLU** yaygın.

### Pratik

- **Soru:** $\mathbf{w} = [0.2, 0.3, 0.9]$, $b = 0.5$, $\mathbf{x} = [0.5, 0.6, 0.1]$ için sigmoid unit'in çıktısı?
    - **Cevap:** $z = 0.87$, $y = \sigma(0.87) \approx 0.70$.
- **Soru:** Aynı unit ReLU ve tanh ile ne verir?
    - **Cevap:** ReLU: $0.87$; tanh: $\tanh(0.87) \approx 0.70$ (tesadüfen sigmoid'e yakın).
- **Soru:** XOR ağında $(1,1)$ için $h_1, h_2, y$?
    - **Cevap:** $h_1 = \text{ReLU}(2) = 2$, $h_2 = \text{ReLU}(1) = 1$, $y = 2 - 2 = 0$.
- **Soru:** Perceptron ile OR için ağırlık ve bias bul.
    - **Cevap:** $w_1 = w_2 = 1$, $b = 0$ (eşik $z > 0$).
- **Soru (Tophat):** Önümüzdeki iki hafta kaç deadline'ın var? (Isınma sorusu.)

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 6 "Neural Networks". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/)
- Minsky, M. & Papert, S. (1969). *Perceptrons: An Introduction to Computational Geometry*. MIT Press.
- Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323, 533–536. [doi:10.1038/323533a0](https://doi.org/10.1038/323533a0)
- Bengio, Y., Ducharme, R., Vincent, P., & Jauvin, C. (2003). A Neural Probabilistic Language Model. *Journal of Machine Learning Research*, 3, 1137–1155. [jmlr.org/papers/v3/bengio03a.html](https://www.jmlr.org/papers/v3/bengio03a.html)
- Goodfellow, I., Bengio, Y., & Courville, A. (2016). *Deep Learning*, Chapter 6 (XOR örneği). MIT Press. [deeplearningbook.org](https://www.deeplearningbook.org/)
- [The Nobel Prize in Physics 2024 — press release](https://www.nobelprize.org/prizes/physics/2024/press-release/)
- PyTorch Tutorials: [Deep Learning with PyTorch](https://docs.pytorch.org/tutorials/beginner/nlp/deep_learning_tutorial.html), [Word Embeddings: Encoding Lexical Semantics](https://docs.pytorch.org/tutorials/beginner/nlp/word_embeddings_tutorial.html)
