---
course: DL
course_title: "Deep Learning"
title: "Lecture 3 — The Perceptron and its Limitations"
language: tr
source: DL/03_perceptron.md
covers:
  - "Supervised binary classification hatırlatması: dataset, baseline classifier'lar (random, majority, nearest neighbor), overfitting, cross-validation, VC dimension, curse of dimensionality"
  - "Biyolojik ilham: nöron, beyin neden kopyalanmaya değer, 100-step rule"
  - "Linear classification: $\\mathbf{w}^\\top\\mathbf{x} + b$'nin geometrisi, bias, hyperplane, binary'den multi-class'a"
  - "Perceptron: model, activation, learning algoritması, adım adım örnek, gradient descent olarak perceptron"
  - "Sınırlar: linearly separable olmayan veri (XOR), initialization ve veri sırasına bağımlılık"
  - "Neden perceptron'dan başlıyoruz? Çünkü feedforward neural network'lerin temeli; convnet ve transformer gibi daha karmaşık network'ler de onun üstüne kurulu. Perceptron'un güçlü ve zayıf yanları hepsinde yankılanır."
  - "(Slayt kaynakları: B. Xue, B. Yanıkoğlu, D. Kauchak; Hagan, Demuth & Beale.)"
sections:
  - {line: 45, title: "3.1 Supervised binary classification — hatırlatma"}
  - {line: 113, title: "3.2 Biyolojik ilham: network'ler neden \"neural\"?"}
  - {line: 134, title: "3.3 Bir nöronu matematiksel olarak nasıl modelleriz?"}
  - {line: 153, title: "3.4 Linear classification"}
  - {line: 246, title: "3.5 Binary'den multi-class'a"}
  - {line: 270, title: "3.6 Perceptron'un activation function'ı"}
  - {line: 278, title: "3.7 Perceptron'u eğitmek"}
  - {line: 362, title: "3.8 Perceptron'a gradient descent gözüyle bakmak"}
  - {line: 433, title: "3.9 Birden çok perceptron: multi-neuron perceptron"}
  - {line: 453, title: "3.10 Sınırlar (limitations)"}
  - {line: 485, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 496, title: "Endüstride"}
  - {line: 503, title: "Pratik"}
  - {line: 512, title: "Kaynaklar"}
---

## Lecture 3 — The Perceptron and its Limitations

**Bu bölümde:**

- Supervised binary classification hatırlatması: dataset, baseline classifier'lar (random, majority, nearest neighbor), overfitting, cross-validation, VC dimension, curse of dimensionality
- Biyolojik ilham: nöron, beyin neden kopyalanmaya değer, 100-step rule
- Linear classification: $\mathbf{w}^\top\mathbf{x} + b$'nin geometrisi, bias, hyperplane, binary'den multi-class'a
- Perceptron: model, activation, learning algoritması, adım adım örnek, gradient descent olarak perceptron
- Sınırlar: linearly separable olmayan veri (XOR), initialization ve veri sırasına bağımlılık

- Neden perceptron'dan başlıyoruz? Çünkü feedforward neural network'lerin temeli; convnet ve transformer gibi daha karmaşık network'ler de onun üstüne kurulu. Perceptron'un güçlü ve zayıf yanları hepsinde yankılanır.
- (Slayt kaynakları: B. Xue, B. Yanıkoğlu, D. Kauchak; Hagan, Demuth & Beale.)

### 3.1 Supervised binary classification — hatırlatma

- Basit bir "zihinsel" task yapan bir fonksiyon $f : \mathbb{R}^n \to \mathbb{R}$ kurmak istiyoruz: elma vs portakal, klasik rock vs Türk sanat müziği gibi.
- Her örnek (dijital görüntü, şarkı...) bir sayısal vektörle temsil edilir: $\mathbf{x} \in \mathbb{R}^n$ (feature engineering ile, zahmetle elde edilmiş).
- Supervised context'teyiz: $N$ vektör ve bunlara eşlik eden scalar label'lar:

$$
D = \left\{ \left(\mathbf{x}^{(i)}, y^{(i)}\right) \right\}_{1 \le i \le N},
\qquad y^{(i)} \in \{+1, -1\} \;(\text{ör. elma } +1,\ \text{portakal } -1)
$$

- **Amaç:** $D$'yi kullanarak, **daha önce görmediği** örneklerle karşılaştığında en küçük prediction error'u verecek $f$'yi tasarlamak / öğrenmek.

| Index | Dim. 1 | ... | Dim. n | Label |
|---|---|---|---|---|
| 1 | 0.5 | ... | -0.3 | +1 |
| 2 | 0.77 | ... | -11.9657 | -1 |
| ... | ... | ... | ... | ... |
| N | -10.54 | ... | 152.63 | -1 |

- Satırlar **sample**, sütunlar **feature**'lar.

#### Temel iş akışı (the key task)

![Training set'te eğit → validation set'te değerlendir → modeli ayarla (döngü) → validation'da en iyi modeli seç → sonucu test set'te doğrula](../../../DL/fig/l03_p004_1.png)

- Test set'e sadece **en sonda**, bir kere bakılır. Validation set'e göre ayar yapıp test'e bakmak = test set'i training'e sızdırmak.

#### Baseline classifier'lar

- **Random classifier:** input'u alır, rastgele bir label atar. Berbat fikir: training data'yı tamamen yok sayar. Düzgün bir classifier her zaman random'dan iyi olmalı.
  - Error rate? $C$ sınıfta tekdüze rastgele tahminle beklenen hata $1 - 1/C$; binary için %50.
- **Majority vote classifier:** her şeye baskın sınıfın label'ını verir. O da kötü: training data'yı (sınıf frekansını) hesaba katar ama **feature'ları yok sayar**. Düzgün bir classifier bundan da iyi olmalı.
  - Error rate? $1 - (\text{çoğunluk sınıfının oranı})$. %95'i negatif olan bir dataset'te %5 hata! Yani imbalanced veride "accuracy %95" hiçbir şey ifade etmeyebilir.
- **Nearest neighbor (NN) classifier:** tüm $\mathbf{x}^{(i)}$ ve $y^{(i)}$'leri belleğe yükle; tahmin edilecek $\mathbf{x}$ gelince en benzer/en yakın training örneğinin label'ını söyle:

$$
k = \arg\min_i \left\| \mathbf{x}^{(i)} - \mathbf{x} \right\|, \qquad \hat{y} = y^{(k)}
$$

  - Training complexity: $O(1)$ (sadece sakla; bellek $O(Nn)$).
  - Inference complexity: her sorgu için $O(Nn)$ (tüm örneklere mesafe).
  - Yorum: istediğimizin tam tersi. Training bir kere yapılır, inference milyonlarca kez; pahalı olanın inference olması kötü. Parametrik modeller (perceptron, NN'ler) bunu tersine çevirir: pahalı training, ucuz inference ($O(n)$).

#### Overfitting ve cross-validation

- **Overtraining / overfitting:**
  - Kırmızı ve yeşil noktaları ayırmak istiyoruz.
  - Model eninde sonunda training'de çok iyi olur...
  - ...ama sadece **bizim training set'imizin özelliklerini** (gürültü dahil) öğrenmiş olur.
  - Training error ile test error arasındaki farka **generalization gap** denir.
- **Cross-validation** dostundur: veriyi $k$ fold'a böl (ör. 5), her seferinde bir fold'u test/validation, kalanları training olarak kullan; $k$ sonucun ortalamasını al.
- Geliştirme boyunca training ve validation error'larını takip et.
- Bunu şöyle düşün: sınavdan önce sadece geçen yılın sorularını ezberleyen öğrenci. Aynı sorular gelirse 100 alır (training), yeni sorular gelince çuvallar (test). Cross-validation, kendine farklı deneme sınavları yapmak gibi.

#### Decision boundary ve VC dimension

- Classifier'lar örneklerin bulunduğu uzayı **decision boundary**'lerle bölgelere ayırır. Classifier'ın karmaşıklığına göre sadece doğru çizebilir (linear classifier) ya da karmaşık eğriler.
- **VC (Vapnik–Chervonenkis) dimension:** bir hypothesis class'ın (olası modeller/fonksiyonlar kümesi) kapasitesinin / karmaşıklığının sayısal ölçüsü. Sınıfın **shatter** edebildiği en büyük nokta kümesinin eleman sayısı; yani o noktaların **tüm** olası binary etiketlemeleri sınıftaki bir fonksiyonla gerçekleştirilebiliyor.
- 2D linear classifier'ın VC dimension'ı **3** (genel olarak $\mathbb{R}^n$'de $n+1$).

![3 nokta her şekilde ayrılabiliyor (shattered); 4 noktanın XOR dizilimi tek doğruyla ayrılamaz](../../../DL/fig/l03_p007_2.png)

#### Curse of dimensionality (tekrar)

- Uzayı düzgün kaplamak için gereken training örneği sayısı boyutla exponential artar: 1 boyut 4 nokta, 2 boyut 16, 3 boyut 64.
- Daha çok boyut → daha iyi betimleme → classifier için daha çok veri. "Feature ne kadar çok o kadar iyi, değil mi?" Hayır, her zaman değil.

### 3.2 Biyolojik ilham: network'ler neden "neural"?

- Beynimiz bilgiyi işlemek ve etrafımızdaki dünyayı modellemek için devasa, birbirine bağlı bir nöron ağı kullanır.
- Basitçe: bir nöron diğer nöronlardan gelen input'ları **dendrite**'lerle toplar; hepsini **toplar**; sonuç bir **threshold**'dan büyükse **fire** eder (sinyal üretir). Sinyal **axon** üzerinden bağlı olduğu diğer nöronlara gider.

![Biyolojik nöron: dendrite'ler, hücre gövdesi, axon](../../../DL/fig/l03_p009_1.png)

#### Neden beyni kopyalamaya çalışalım?

- İnsanlar inanılmaz **pattern-recognition** makineleri. Görme, motor kontrol, dil anlama gibi karmaşık task'leri çok iyi yaparız.
- Beyin dünyadan "input" alır, kategorize eder (bu bir örümcek; bu dondurma), sonra bir "output" üretir (örümcekten kaç; dondurmayı tat). Bunu otomatik, hızlı ve neredeyse zahmetsiz yapar.
- Yani akıllı makine yapmanın bir yolu, insan beyninin (organizasyon prensiplerini) taklit etmek.

#### Ama beyin çok karmaşık

- Son derece karmaşık, non-linear ve **paralel** bir bilgisayar: yaklaşık $10^{11}$ nöron (güncel tahmin ~86 milyar), nöron başına yaklaşık $10^4$ bağlantı.
- **100-step rule:** tek bir nöron birkaç milisaniyede çalışır; karmaşık algısal kararlar birkaç yüz milisaniyede verilir. Demek ki hesaplama en fazla ~100 **seri** adım içerir ve nörondan nörona giden bilgi çok küçüktür (birkaç bit). Sonuç: beyin derin bir seri program değil, **devasa paralel** bir hesaplama yapıyor.
  - "Hızlı düşün: savaş mı, kaç mı?"
- Nöronlar şekil ve yapı olarak tekdüze değil. Network'ün **bağlantıları** ve tek tek **synapse**'lerin gücü network'ün işlevini belirler. (ANN'de bunun karşılığı: mimari + ağırlıklar.)
- Computational neuroscientist'ler beyni bu perspektiften inceliyor; yayınlarını takip et, düzenli olarak ANN'lerde neredeyse doğrudan kullanılabilecek bulgular raporluyorlar.

### 3.3 Bir nöronu matematiksel olarak nasıl modelleriz?

#### İlk deneme: McCulloch & Pitts (1943)

- Nöronun ilk matematiksel modeli. Nöral aktivite binary input/output'lu **logic gate**'lerle modellenir.
- Input'ların toplamı threshold'un üstünde mi, ona bakar; **ağırlık yok**.

#### İkinci deneme: Perceptron (Rosenblatt, 1958–62)

- **Perceptron = linear model + non-linear activation function.**

$$
z = g(\mathbf{x}, \mathbf{w}) = \sigma\Big( \sum_{i=0}^{n} w_i x_i \Big), \qquad x_0 = 1
$$

- $x_0 = 1$ sabit input'u sayesinde $w_0$ bias rolünü oynar. $\sigma$ burada step function: "output pozitif mi değil mi?"

![Perceptron: sabit 1 ve x_1..x_n input'ları ağırlıklarla çarpılır, toplanır (weighted sum), step function'dan geçer](../../../DL/fig/l03_p015_1.png)

### 3.4 Linear classification

#### Orijinden geçen doğru

- Herhangi bir $(w_1, w_2)$ çifti orijinden geçen bir doğru tanımlar:

$$
0 = w_1 x_1 + w_2 x_2, \qquad \text{ör. } \mathbf{w} = [1, 2]^\top:\ 0 = 1 x_1 + 2 x_2
$$

- Bu doğruyu **ağırlık vektörüne dik** doğru olarak da görebiliriz: doğru üzerindeki her $\mathbf{x}$ için $\mathbf{w}^\top\mathbf{x} = 0$, yani $\mathbf{x} \perp \mathbf{w}$.

#### Bias: doğruyu orijinden uzaklaştırmak

- Bir sabit ekle:

$$
0 = w_1 x_1 + w_2 x_2 + b
$$

- Örnek: $w_1 = 1$, $w_2 = 1$, $b = 1$ → $0 = x_1 + x_2 + 1$; doğru artık eksenleri $-1$'de keser.

#### Linear classifier

- 2D feature vektörleri ve iki sınıf (pratiklik için 0 ve 1) varsayalım:

$$
z = g(\mathbf{x}, \mathbf{w}, b) = \mathbf{w}^\top \mathbf{x} + b,
\qquad
\text{class label} = \begin{cases} 1, & z \ge 0 \\ 0, & z < 0 \end{cases}
$$

- $z$: **class score**, $\mathbf{w}$: weight vector, $b$: bias ($\mathbf{w}, b$ = **parameters**), $\mathbf{x}$: input.
- Linear classifier'lar büyük ve önemli bir aile; ortak noktaları: class score'u **linear bir fonksiyonla** hesaplamaları.

#### Örnek: logical AND

![AND doğruluk tablosu ve her satırın getirdiği kısıt: b<0, w2+b<0, w1+b<0, w1+w2+b>0](../../../DL/fig/l03_p019_1.png)

- Dataset'teki her örnek bir kısıt daha getirir:
  - $(0,0) \to 0$: $b < 0$
  - $(0,1) \to 0$: $w_2 + b < 0$
  - $(1,0) \to 0$: $w_1 + b < 0$
  - $(1,1) \to 1$: $w_1 + w_2 + b > 0$
- Bu kısıtları sağlayan $\mathbf{w}$ ve $b$'yi bulmak = **modeli eğitmek**.
- Bir çözüm: $\mathbf{w} = [1, 1]^\top$, $b = -1.5$. Kontrol: $-1.5 < 0$, $-0.5 < 0$, $-0.5 < 0$, $0.5 > 0$. Hepsi tamam.

#### Geometrik yorum

- Linear class score fonksiyonu, data space'i iki **half-space**'e bölen bir doğrudur.
- AND örneğinde **decision boundary**: $x_1 + x_2 - 1.5 = 0$. Eksenleri $(1.5, 0)$ ve $(0, 1.5)$'te keser.
  - $x_1 + x_2 - 1.5 > 0$ tarafı: sadece $(1,1)$ → "+"
  - $x_1 + x_2 - 1.5 < 0$ tarafı: $(0,0), (0,1), (1,0)$ → "−"
- $\mathbf{w}$ ve $b$'yi hesaplayabilirsen, yeni bir $\mathbf{x}$'i $g(\mathbf{x}, \mathbf{w}, b)$'nin **işaretine** bakarak sınıflandırırsın. Linear classifier'lar için: **training == $\mathbf{w}$ ve $b$'yi bulmak**.
- **Ağırlık vektörü**, output'u 1 olması gereken tarafı gösterir (pozitif çıktılı vektörler sınırın o tarafında kalır).
- **Bias** sınırın **konumunu** belirler.
- $b$'yi bulmak istersen, sınır üzerindeki bir $\mathbf{p}$ noktası için $\mathbf{w}^\top\mathbf{p} + b = 0$'ı çöz. Örnek: $\mathbf{p} = (1.5, 0)$, $\mathbf{w} = [1,1]^\top$ → $1.5 + b = 0$ → $b = -1.5$.

#### Boyut arttıkça

| Uzay | Sınır | Ağırlık sayısı | Denklem |
|---|---|---|---|
| 2D | doğru | 3 | $0 = w_1x_1 + w_2x_2 + b$ |
| 3D | düzlem | 4 | $0 = w_1x_1 + w_2x_2 + w_3x_3 + b$ |
| nD | hyperplane | $n+1$ | $0 = b + \sum_{i=1}^n w_i x_i$ |

#### İki temel soru

1. Böyle bir doğruyu nasıl buluruz? (Nasıl **eğitiriz**?)
2. Her doğru diğeri kadar iyi mi? (Eğitilmiş her classifier eşit derecede iyi mi?)

- Bu iki soruya verdiğin cevaba göre farklı linear classifier'lar elde edersin: **perceptron**, **support vector machine** (en geniş margin'li doğru), **linear discriminant analysis**, **logistic regression** vb.

#### Bias trick ve projection

- $M$ boyutlu feature ve ağırlıklara geçelim; kolaylık için bias'ı ağırlık vektörüne gömelim:

$$
\mathbf{w} = [w_0 = b, w_1, \dots, w_M]^\top,
\qquad
\mathbf{x} = [1, x_1, \dots, x_M]^\top,
\qquad
g(\mathbf{x}) = \mathbf{w}^\top \mathbf{x}
$$

- Hatırlatma: $\mathbf{w}^\top\mathbf{x} = \|\mathbf{w}\|\,\|\mathbf{x}\| \cos\theta$. $\mathbf{x}$'in $\mathbf{w}$ üzerine izdüşümünün uzunluğu:

$$
\|\mathbf{x}\| \cos\theta = \frac{\mathbf{w}^\top \mathbf{x}}{\|\mathbf{w}\|}
$$

- Yani class score, $\mathbf{x}$'in $\mathbf{w}$ yönünde ne kadar ilerde olduğunun (ölçeklenmiş) ölçüsü; işareti hangi tarafta olduğunu söyler. ($\theta < 90°$ → pozitif, $\theta > 90°$ → negatif.)

### 3.5 Binary'den multi-class'a

- Toplam $C > 2$ label var, ama her örnek yine sadece **birine** atanabilir (multi-class; her örneğin birden çok label alabildiği durum ise multi-label). Binary classification'ı nasıl genişletiriz?

| Fikir | Kaç classifier? | Nasıl? | Problem |
|---|---|---|---|
| #1 One-vs-rest | $C - 1$ (ya da $C$) | Her biri bir sınıfı geri kalanlardan ayırır | Belirsiz (ambiguous) bölgeler |
| #2 One-vs-one | $C(C-1)/2$ | Her biri bir sınıf **çiftini** ayırır | Belirsiz bölgeler |
| #3 $C$ discriminant + büyüklük | $C$ | Sadece işarete değil, $f_k$'nin **büyüklüğüne** bakılır | Belirsizlik yok |

![One-vs-rest: iki classifier'ın "C1" ve "C2" dediği yeşil bölge belirsiz](../../../DL/fig/l03_p024_1.png)

![One-vs-one: üç pairwise classifier'ın oylarının eşit kaldığı orta bölge belirsiz](../../../DL/fig/l03_p025_1.png)

- Fikir #3 kuralı: $\mathbf{x}$, $C_k$'ya atanır eğer

$$
f_k(\mathbf{x}) > f_i(\mathbf{x}) \quad \forall i \ne k
$$

![C discriminant fonksiyonu ve argmax: uzay belirsizliksiz bölgelere ayrılır](../../../DL/fig/l03_p026_1.png)

- Bu, bugünkü neural network classifier'ların yaptığının aynısı: $C$ output nöronu, en büyük değeri veren kazanır (argmax; Lecture 4'te softmax ile).

### 3.6 Perceptron'un activation function'ı

- Nöronun fire edip etmeyeceğine karar verir. **Squashing function** da denir, çünkü nöron output'unun genliğini sınırlar (ayrıntısı Lecture 4'te).
- Output'un belli bir aralıkta kalmasını sağlar: $[-1, +1]$ ya da $[0, 1]$ gibi.
- Tarihsel olarak popüler: step function ve **sigmoid**.

![Activation function örnekleri; tarihsel olarak popüler olan sigmoid](../../../DL/fig/l03_p028_1.png)

### 3.7 Perceptron'u eğitmek

- **Amaç:** (var olduğunu varsayarak) training data'da **sıfır classification error** veren hyperplane'i (yani $\mathbf{w}$'yi) bulmak; yani veri tarafından dayatılan tüm kısıtları sağlamak.
- İteratif bir algoritma; dataset'teki her örneği sırayla dolaşır.
- Rastgele bir $\mathbf{w}$ ile başlar; bir input için output'un işareti yanlışsa, hyperplane'i classification error'u azaltacak şekilde doğru yöne **biraz** kaydırır; tekrar eder.

#### Sezgi: tek bir örnekle (bias yok)

- Başlangıç: $\mathbf{w} = [1, 0]^\top$. Sınır $0 = 1 \cdot x_1 + 0 \cdot x_2$, yani $x_2$ ekseni; sağ taraf POSITIVE, sol taraf NEGATIVE.
- Örnek: $\mathbf{x} = [-1, 1]^\top$, $y > 0$ (pozitif).
  - $1 \times (-1) + 0 \times 1 = -1$ → negatif tahmin, **yanlış**.
- Neden yanlış yaptık? Bu değerin pozitif olmasını istiyoruz; $\mathbf{x}$'i değiştiremeyiz, sadece $\mathbf{w}$'yi.
  - $x_1 = -1$ ile $w_1 = 1$ çarpımı **yanlış yönde** katkı yaptı → $w_1$'i **azalt** ($1 \to 0$).
  - $x_2 = 1$ pozitif bir feature; katkı yapabilirdi ama $w_2 = 0$ olduğu için yapmadı → $w_2$'yi **artır** ($0 \to 1$).
  - Yeni $\mathbf{w} = [0, 1]^\top$: $0 \cdot (-1) + 1 \cdot 1 = 1 > 0$. Doğru!
- Geometrik olarak da mantıklı: $\mathbf{w}$, yanlış sınıflanan pozitif örneğe doğru döndü; sınır artık $x_1$ ekseni.
- Sonraki örnek: $(1, -1)$, negatif. $0 \times 1 + 1 \times (-1) = -1$ → negatif tahmin, **doğru**. Hiçbir şey yapma!

#### Kuralları formüle etmek

- Yanlış tahminde her ağırlık için dört durum:

| Label | Feature $x_i$ | Tahmin | Ne yap? | $\text{label} \times x_i$ |
|---|---|---|---|---|
| + | + | − (yanlış) | $w_i$'yi artır → daha pozitif tahmin | $1 \cdot 1 = 1$ |
| + | − | − (yanlış) | $w_i$'yi azalt → daha pozitif tahmin | $1 \cdot (-1) = -1$ |
| − | + | + (yanlış) | $w_i$'yi azalt → daha negatif tahmin | $(-1) \cdot 1 = -1$ |
| − | − | + (yanlış) | $w_i$'yi artır → daha negatif tahmin | $(-1)(-1) = 1$ |

- Son sütun tam olarak yapılması gereken değişikliğin işareti! Dört kural tek satıra iner: $w_i \leftarrow w_i + x_i \times \text{label}$.

#### Perceptron learning algorithm

```text
repeat until convergence (ya da belli sayıda iteration):
    for each training example (x, label):
        a = b + Σ_i w_i x_i                # class score
        if a × label ≤ 0:                  # uyuşmuyorlar (0 da yanlış sayılır!)
            for each w_i:
                w_i = w_i + x_i × label
            b = b + label
```

- Not: kontrol, score'un (pre-activation $a$) ya da $\operatorname{sign}(a)$'nın işaretiyle yapılır. Slayttaki $\text{prediction} = \sigma(b + \sum w_i x_i)$, $\sigma$ işaret fonksiyonu ($\pm 1$) ise doğru; sigmoid gibi hep pozitif bir $\sigma$ ile $\text{prediction} \times \text{label}$ kontrolü çalışmaz.
- Hocanın notu: input'ları $[-1, +1]$'e normalize edersen iyi çalışıyor gibi görünüyor.

#### Adım adım örnek

- Veri (bias yok): $(1,1) \to -$, $(-1,1) \to +$, $(0.5,-1) \to +$, $(-1,-1) \to +$. Başlangıç $\mathbf{w} = [1, 0]^\top$.

| Adım | Örnek (label) | $\mathbf{w}$ | Skor $\mathbf{w}^\top\mathbf{x}$ | Sonuç | Yeni $\mathbf{w}$ |
|---|---|---|---|---|---|
| 1 | $(1,1)$ (−) | $[1, 0]$ | $1$ | yanlış | $[1-1,\ 0-1] = [0, -1]$ |
| 2 | $(-1,1)$ (+) | $[0, -1]$ | $-1$ | yanlış | $[0-1,\ -1+1] = [-1, 0]$ |
| 3 | $(0.5,-1)$ (+) | $[-1, 0]$ | $-0.5$ | yanlış | $[-0.5, -1]$ |
| 4 | $(-1,1)$ (+) | $[-0.5, -1]$ | $-0.5$ | yanlış | $[-1.5, 0]$ |
| 5 | $(0.5,-1)$ (+) | $[-1.5, 0]$ | $-0.75$ | yanlış | $[-1, -1]$ |
| 6 | $(-1,1)$ (+) | $[-1, -1]$ | $0$ | **yanlış** (0 yanlış sayılır) | $[-2, 0]$ |
| 7 | $(0.5,-1)$ (+) | $[-2, 0]$ | $-1$ | yanlış | $[-2+0.5,\ 0-1] = [-1.5, -1]$ |

- (Aradaki $(1,1)$ ve $(-1,-1)$ ziyaretleri doğru sınıflandığı için güncelleme yapılmadı.)
- Son $\mathbf{w} = [-1.5, -1]^\top$ ile skorlar: $(1,1) \to -2.5$, $(-1,1) \to 0.5$, $(0.5,-1) \to 0.25$, $(-1,-1) \to 2.5$. **Tüm örnekler doğru sınıflandı.**
- **Sıfırın yanlış sayılması önemli:** böylece her şeyi sıfırda bırakan "hepsi sıfır ağırlık" çözümünü öğrenmekten kaçınırız (6. adım).
- **Monotonluk yok:** yanlış sınıflanan bir input için ağırlıkları güncellerken, daha önce doğru sınıflanan input'lar yanlışa dönebilir (bak: $(-1,1)$ 2. adımda düzeldi, 3. adımdan sonra yine bozuldu). Toplam hata **monoton azalmaz**.

```python
import numpy as np

X = np.array([[1, 1], [-1, 1], [0.5, -1], [-1, -1]], dtype=float)
y = np.array([-1, 1, 1, 1])
w = np.array([1.0, 0.0])
for epoch in range(10):
    errors = 0
    for xi, yi in zip(X, y):
        if (w @ xi) * yi <= 0:          # 0 da yanlış sayılır
            w = w + yi * xi
            errors += 1
    if errors == 0:
        break
print(w, X @ w)   # [-1.5 -1. ] [-2.5  0.5  0.25  2.5 ]
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (yukarıdaki tabloyu üretir).

### 3.8 Perceptron'a gradient descent gözüyle bakmak

- Her örneği doğru sınıflandıran $\mathbf{w}$'yi arıyoruz:

$$
\mathbf{w}^\top \mathbf{x} \ge 0 \text{ eğer } y = +1,
\qquad
\mathbf{w}^\top \mathbf{x} < 0 \text{ eğer } y = -1
$$

- Ya da tek satırda: $\mathbf{w}^\top \mathbf{x}^{(i)} y^{(i)} \ge 0,\ \forall i$.
- Başka deyişle **misclassification error**'u minimize etmek istiyoruz (**perceptron criterion**):

$$
E(\mathbf{w}) = -\sum_{i \in \mathcal{M}} \mathbf{w}^\top \mathbf{x}^{(i)} y^{(i)}
$$

  - $\mathcal{M}$: yanlış sınıflanan input'ların kümesi. Yanlış sınıflanan her örnek için $\mathbf{w}^\top\mathbf{x}^{(i)}y^{(i)} \le 0$, yani her terim $E$'ye **pozitif** katkı yapar; hepsi doğruysa $E = 0$.
- Bu bir **optimization problemi**. $E(\mathbf{w})$ parçalı lineer (piece-wise linear); türevi (sınır noktaları dışında) var. Linear fonksiyon $\mathbf{a}^\top\mathbf{w}$'nin gradient'i $\mathbf{a}$ (Lecture 2):

$$
\frac{dE(\mathbf{w})}{d\mathbf{w}} = -\sum_{i \in \mathcal{M}} \mathbf{x}^{(i)} y^{(i)}
$$

- Gradient descent ile minimizasyon ($\eta$: learning rate):

$$
\mathbf{w}_{\tau+1} = \mathbf{w}_{\tau} - \eta \nabla E(\mathbf{w}) = \mathbf{w}_{\tau} + \eta \sum_{i \in \mathcal{M}} \mathbf{x}^{(i)} y^{(i)}
$$

- Tek örnekle (stochastic GD) güncellersek:

$$
\mathbf{w}_{\tau+1} = \mathbf{w}_{\tau} + \eta\, \mathbf{x}^{(i)} y^{(i)}
$$

- $\eta = 1$ koyarsan, 3.7'deki kuralın **aynısı**. Yani perceptron algoritması aslında perceptron criterion üzerinde SGD.

```text
Do
    for each input (x^(i), y^(i)):
        doğru sınıflandıysa hiçbir şey yapma
        değilse ağırlık vektörünü classification error'u azaltacak şekilde kaydır
until convergence
```

- GD bu optimization problemini çözmenin tek yolu değil (ör. linear programming ile feasibility problemi olarak da çözülebilir).
- scikit-learn'deki `Perceptron` da tam olarak bunu söylüyor:

```text
``Perceptron`` is a classification algorithm which shares the same
underlying implementation with ``SGDClassifier``. In fact,
``Perceptron()`` is equivalent to `SGDClassifier(loss="perceptron",
eta0=1, learning_rate="constant", penalty=None)`.
```

```python
>>> from sklearn.datasets import load_digits
>>> from sklearn.linear_model import Perceptron
>>> X, y = load_digits(return_X_y=True)
>>> clf = Perceptron(tol=1e-3, random_state=0)
>>> clf.fit(X, y)
Perceptron()
>>> clf.score(X, y)
0.939...
```

> Kaynak: [sklearn.linear_model.Perceptron — scikit-learn docs](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Perceptron.html) — scikit-learn, [sklearn/linear_model/_perceptron.py#L137-L157](https://github.com/scikit-learn/scikit-learn/blob/71b0fffcd446acc247eb3765ebf5581e79aec801/sklearn/linear_model/_perceptron.py#L137-L157)

- Digits 10 sınıflı; scikit-learn bunu one-vs-rest ile $C$ perceptron eğiterek ve en büyük skoru seçerek (3.5'teki Fikir #3 gibi) yapıyor.

### 3.9 Birden çok perceptron: multi-neuron perceptron

- $R$ input, $S$ nöron: "multi-neuron perceptron" ya da "single-layer" network.
- Her nöronun kendi decision boundary'si var. Dolayısıyla $S$ nöronlu bir perceptron input'u potansiyel olarak $2^S$ kategoriye ayırabilir (her nöron bir bit).
- Her nöronun ağırlıkları $\mathbf{W}$'nin bir **satırında**:

$$
\mathbf{W} =
\begin{bmatrix}
w_{11} & w_{12} & \cdots & w_{1R} \\
w_{21} & w_{22} & \cdots & w_{2R} \\
\vdots & \vdots & \ddots & \vdots \\
w_{S1} & w_{S2} & \cdots & w_{SR}
\end{bmatrix} \in \mathbb{R}^{S \times R},
\qquad
\mathbf{z} = \sigma(\mathbf{W}\mathbf{x} + \mathbf{b}) \in \mathbb{R}^{S}
$$

- PyTorch'taki `nn.Linear(R, S)` tam olarak bu: `weight` shape'i `(S, R)` (out_features, in_features).

### 3.10 Sınırlar (limitations)

#### Yakınsama garantisi (iyi haber)

- Monoton olmamasına rağmen, veri **linearly separable** ise algoritmanın **sonlu sayıda adımda** kesin bir çözüm bulacağı garanti (**perceptron convergence theorem**, Novikoff 1962). Adım sayısı $(R/\gamma)^2$ ile sınırlı; $R$ en büyük $\|\mathbf{x}\|$, $\gamma$ verinin margin'i.
- Ama **en iyi** çözüm olmak zorunda değil; sadece **bir** çözüm (kısıtları sağlayan ilk doğru). Benzer davranan başka algoritma? Örneğin k-means da sonlu adımda yakınsar ama bulduğu çözüm initialization'a bağlıdır ve en iyisi olmayabilir. "En iyi doğru"yu (maximum margin) seçen yaklaşım ise SVM.

#### Linearly separable değilse (kötü haber)

- Veri lineer ayrılabilir değilse single-layer perceptron onu öğrenemez; algoritma **hiç yakınsamaz** (sonsuza kadar güncellemeye devam eder).

| Boolean AND | Boolean XOR |
|---|---|
| $(1,1)$ tek başına bir köşede; tek doğru ayırır | $(0,1), (1,0)$ bir sınıf, $(0,0), (1,1)$ öbür sınıf; köşegenler çapraz, **tek doğru ayıramaz** |

- XOR'un imkânsızlığının cebirsel kanıtı: kısıtlar
  - $(0,0) \to 0$: $b < 0$
  - $(1,1) \to 0$: $w_1 + w_2 + b < 0$
  - $(0,1) \to 1$: $w_2 + b \ge 0$
  - $(1,0) \to 1$: $w_1 + b \ge 0$
  - Son ikisini topla: $w_1 + w_2 + 2b \ge 0$. İlk ikisini topla: $w_1 + w_2 + 2b < 0$. **Çelişki.**
- Diğer lineer ayrılamaz örnekler: iç içe halkalar, spiral'ler, satranç tahtası deseni.
- **Çözüm:** multilayer network'ler ve **backpropagation** lineer ayrılamazlık sorununu halleder (Lecture 4). Ama aşağıdaki diğer sorunlar kalır.
  - Örneğin XOR = (OR) AND (NOT AND): bir hidden layer'da OR ve NAND nöronu, output'ta AND nöronu.

#### Initialization ve veri sırasına bağımlılık

- Perceptron'un bulduğu çözüm $\mathbf{w}$'nin **başlangıcına** ve verinin **sunulma sırasına** (input scheduling) bağlıdır. "Kötü sıra" örneğinde algoritma önce hep bir sınıfı görür, sınırı o sınıfa göre kaydırır, sonra diğer sınıf gelince zikzak çizer; sonuç sınır bir sınıfa çok yakın kalabilir.
- Bu yüzden training sırasını **rastgeleleştirmek şart**. Verileri training'den önce **shuffle** ederiz ki farklı sınıflardan örnekler rastgele gelsin ve hiçbir sınıf yok sayılmasın / öne çıkmasın.
- **Imbalanced** dataset'lerde bu ciddi bir baş ağrısı olur (bir sınıf %99 ise shuffle da onu dengelemez; class weighting, oversampling gibi çözümler gerekir).
- Bunu şöyle düşün: jüri üyesi önce 50 kişilik tek bir takımın savunmasını dinleyip kararını büyük ölçüde verirse, karşı tarafın son 5 dakikası yetmez. Sırayı karıştırmak tarafsızlık sağlar.

### Sık yapılan hatalar / sınav tuzakları

- Perceptron XOR'u öğrenemez; ama bir hidden layer'lı network öğrenir. "Neural network XOR'u çözemez" yanlış.
- Perceptron güncellemesinde skor **tam sıfır** ise yanlış say ($\le 0$ kontrolü). Aksi halde $\mathbf{w} = \mathbf{0}$ başlangıcında hiç öğrenmez.
- Perceptron yakınsasa bile bulduğu doğru **tek** değil ve margin açısından **en iyi** değil (SVM ile karıştırma).
- Perceptron criterion $E(\mathbf{w})$ sadece **yanlış sınıflananlar** üzerinden toplanır; doğru sınıflananlar gradient'e katkı yapmaz.
- One-vs-rest ve one-vs-one'da belirsiz bölgeler var; argmax (büyüklüğe bakmak) bunu çözer.
- VC dimension: 2D linear classifier için 3; 4 değil. "Herhangi 4 nokta" değil, "**bazı** 3 nokta shatter edilebiliyor ve **hiçbir** 4 nokta edilemiyor" anlamına gelir.
- Nearest neighbor'ın training'i ucuz, inference'ı pahalı; parametrik modellerde tersi.
- Majority vote baseline'ını unutma: imbalanced veride yüksek accuracy anlamsız olabilir.

### Endüstride

- Saf perceptron bugün nadiren kullanılır, ama aynı yapı (linear layer + activation) her neural network'ün yapı taşı: PyTorch `nn.Linear` + activation.
- Linear classifier'lar (logistic regression, linear SVM) büyük, sparse ve yüksek boyutlu veride (text classification, CTR tahmini) hâlâ çok yaygın baseline: scikit-learn `LogisticRegression`, `LinearSVC`, `SGDClassifier`.
- Her yeni modeli random ve majority baseline'ına karşı raporlamak iyi pratik; scikit-learn'de `DummyClassifier(strategy="most_frequent")`.
- Model seçimi train/validation/test ayrımı ve cross-validation ile: `sklearn.model_selection.KFold`, `cross_val_score`.

### Pratik

1. AND için $\mathbf{w} = [1,1]$, $b = -1.5$ çalışıyor. OR için bir $(\mathbf{w}, b)$ bul. → $\mathbf{w} = [1,1]$, $b = -0.5$ (kontrol: $-0.5 < 0$; $0.5, 0.5, 1.5 > 0$).
2. NAND için? → $\mathbf{w} = [-1,-1]$, $b = 1.5$.
3. XOR'u OR, NAND ve AND perceptron'larıyla iki katmanda kur. → $h_1 = \text{OR}(x)$, $h_2 = \text{NAND}(x)$, $y = \text{AND}(h_1, h_2)$.
4. $\mathbf{w} = [0,0]$, $b = 0$ ile başlayan perceptron, XOR üzerinde 100 epoch sonra hâlâ hata yapıyor mu? → Evet, her epoch'ta güncelleme sürer (yakınsamaz).
5. 5 sınıf için one-vs-one kaç binary classifier ister? → $5 \cdot 4 / 2 = 10$.
6. Bir boundary üzerindeki nokta $(2, 0)$ ve $\mathbf{w} = [1, 3]$ ise $b$? → $2 + b = 0 \Rightarrow b = -2$.

### Kaynaklar

- Rosenblatt, F. (1958). The perceptron: A probabilistic model for information storage and organization in the brain. *Psychological Review*, 65(6), 386–408. [doi:10.1037/h0042519](https://doi.org/10.1037/h0042519)
- McCulloch, W. S., Pitts, W. (1943). A logical calculus of the ideas immanent in nervous activity. *Bulletin of Mathematical Biophysics*, 5, 115–133. [doi:10.1007/BF02478259](https://link.springer.com/article/10.1007/BF02478259)
- Minsky, M., Papert, S. (1969). *Perceptrons: An Introduction to Computational Geometry*. MIT Press.
- Novikoff, A. B. J. (1962). On convergence proofs for perceptrons. *Symposium on the Mathematical Theory of Automata*, 12, 615–622.
- Bishop, C. M. (2006). *Pattern Recognition and Machine Learning*, Bölüm 4.1 (Discriminant functions, perceptron algorithm). [Microsoft Research (ücretsiz PDF)](https://www.microsoft.com/en-us/research/publication/pattern-recognition-machine-learning/)
- Hagan, M. T., Demuth, H. B., Beale, M. H., De Jesús, O. *Neural Network Design* (2. baskı), Bölüm 4 (Perceptron learning rule). [hagan.okstate.edu/nnd.html](https://hagan.okstate.edu/nnd.html)
- Zhang et al. *Dive into Deep Learning*, Bölüm 4 (Linear Neural Networks for Classification). [d2l.ai](https://d2l.ai/chapter_linear-classification/index.html)
- Goodfellow, Bengio, Courville (2016). *Deep Learning*, Bölüm 5 (Machine Learning Basics: capacity, overfitting, VC dimension). [deeplearningbook.org](https://www.deeplearningbook.org/)
