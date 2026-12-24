---
course: DL
course_title: "Deep Learning"
title: "Lecture 10 — Unsupervised and Self-Supervised Deep Learning"
language: tr
source: DL/10_unsupervised_self_supervised.md
covers:
  - "Unsupervised learning'e neden önem veriyoruz: Hinton'un parametre argümanı, LeCun'un pastası, bit argümanı"
  - "Autoencoder ailesi: vanilla (ve PCA ile ilişkisi), denoising, stacked, deep, convolutional, masked (MAE), sequence-to-sequence, contractive"
  - "Pretext task'ler: rotation, relative patch location, jigsaw, inpainting, colorization, video colorization"
  - "Contrastive learning: triplet loss, InfoNCE, SimCLR, MoCo (v1/v2), CPC, CLIP, DenseCL"
  - "Negatifsiz self-distillation: DINO"
sections:
  - {line: 35, title: "10.1 Unsupervised deep learning: no labels, just data"}
  - {line: 76, title: "10.2 Autoencoders (reconstruction ile self-supervision)"}
  - {line: 252, title: "10.3 Daha fazla self-supervision: pretext task'ler"}
  - {line: 282, title: "10.4 Daha genel bir pretext task: contrastive learning"}
  - {line: 415, title: "10.5 Momentum contrastive learning (MoCo)"}
  - {line: 535, title: "10.6 Diğer örnekler"}
  - {line: 593, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 607, title: "Endüstride"}
  - {line: 620, title: "Kaynaklar"}
---

## Lecture 10 — Unsupervised and Self-Supervised Deep Learning

**Bu bölümde:**

- Unsupervised learning'e neden önem veriyoruz: Hinton'un parametre argümanı, LeCun'un pastası, bit argümanı
- Autoencoder ailesi: vanilla (ve PCA ile ilişkisi), denoising, stacked, deep, convolutional, masked (MAE), sequence-to-sequence, contractive
- Pretext task'ler: rotation, relative patch location, jigsaw, inpainting, colorization, video colorization
- Contrastive learning: triplet loss, InfoNCE, SimCLR, MoCo (v1/v2), CPC, CLIP, DenseCL
- Negatifsiz self-distillation: DINO

### 10.1 Unsupervised deep learning: no labels, just data

- Amaç: ham verideki zengin pattern'leri **label olmadan** derin network'lerle yakalamak.
- İki büyük kol:
  - **Generative models**: ham veri dağılımını yeniden yarat (Lecture 11).
  - **Self-supervised learning**: semantik anlama gerektiren "puzzle" task'leri.
- Bu derste: **autoencoder'lar ve türevleri** ve **contrastive learning**.

#### Peki neden önemsiyoruz?

- **Geoffrey Hinton** (2014 Reddit AMA): "The brain has about $10^{14}$ synapses and we only live for about
  $10^{9}$ seconds. So we have a lot more parameters than data. This motivates the idea that we must do a lot of
  unsupervised learning since the perceptual input (including proprioception) is the only place we can get
  $10^{5}$ dimensions of constraint per second."
  - Yani: parametre sayısı veri sayısından çok fazla; label'lar bu açığı kapatamaz, ancak duyusal input'un
    kendisi (unsupervised) yeterince "kısıt" sağlar.
- **Yann LeCun** (NIPS'16 keynote), sağduyulu ve genelleyen makineler için muazzam bilgi gerekir. **"LeCake"**:
  - **Pure reinforcement learning** = pastanın üstündeki **kiraz** (reward sinyalinden öğren; çok az bilgi)
  - **Supervised learning** = **krema** (insanın verdiği annotation'lardan öğren)
  - **Unsupervised learning** = **pastanın kendisi** (annotation'sız veriden öğren; bilginin çoğu burada)

#### Unsupervised learning lehine argümanlar

- **Pratik**: label oluşturmak, annotation ve bakımı zaman alıcı; başlı başına zor bir disiplin.
- **Felsefi**:
  - İnsan bebeklerinin öğrenme şeklinden esinlenir.
  - Dünyanın mental modelini kurmak (K. Craik): "mind is a predictive modeling engine"; bir organizma kafasının
    içinde dış gerçekliğin ve kendi olası eylemlerinin "küçük ölçekli bir modelini" taşır.
- **Bit argümanı**: ImageNet (1.28M image, 1000 kategori, 256×256):
  - Supervised: $\log_2(1000) \times 1.28\text{M} \approx 10 \times 1.28\text{M} \approx 12.8$ Mbit.
  - Unsupervised: image başına $256 \times 256 \times 3 \times 8 \approx 1.57$ Mbit; tüm dataset için
    $\approx 2 \times 10^{12}$ bit $\approx 2000$ Gbit → yaklaşık **150.000 kat** fazla.
  - Argümandaki kusur: tüm bitler eşit değil. 8-bit'lik bir renk kanalı bilgisi, insan diline hizalanmış bir
    kategorik sınıflandırma bitinden çok daha az şey anlatır.
- **Pragmatik**: compute gücü, DL mühendislik pratikleri, dataset'ler ve çok sayıda araştırmacı sayesinde hızla
  ilerleyen bir alan; sadece akademik ilgi değil, production'da etkisi var (ör. BERT, Google Search ve Assistant'ta kullanıldı).

![Unsupervised / self-supervised yöntemlerin taksonomisi](../../../DL/fig/l10_p006_1.png)

![Genel fikir: veriden kendi kendine sinyal üret, representation öğren, downstream task'e aktar](../../../DL/fig/l10_p007_1.png)

### 10.2 Autoencoders (reconstruction ile self-supervision)

- **Autoencoder (AE)**: input'unu output layer'ında yeniden üretmek üzere eğitilmiş feed-forward network.
  - **Encoder** (feed-forward, bottom-up): $h = f_\theta(x)$
  - **Decoder** (feedback, generative, top-down): $\hat{x} = g_\phi(h)$
  - Loss: reconstruction hatası, ör. $\mathcal{L} = \lVert x - g_\phi(f_\theta(x)) \rVert_2^2$
- Decoder'ın içinde ne olduğu önemli.
- **Identity öğrenmesini engellemek için kısıt şart**: bottleneck (dar code), sparsity, noise vb. Aksi hâlde network
  input'u olduğu gibi kopyalar, hiçbir şey öğrenmez.
- Bunu şöyle düşün: bir metni 10 kelimelik bir özete sıkıştırıp sonra özetten metni geri yazmaya çalışıyorsun.
  Özet ne kadar darsa o kadar "önemli olanı" seçmek zorundasın. Özete sınırsız yer verirsen metni aynen kopyalarsın.

![Autoencoder: encoder → code → decoder, input'u yeniden üret](../../../DL/fig/l10_p009_1.png)

#### Linear AE ve PCA

- Hidden ve output layer'ları **linear** ise ve squared error minimize ediliyorsa, AE data'nın linear fonksiyonu olan
  hidden unit'ler öğrenir.
- $K$ hidden unit, ilk $K$ **principal component** ile **aynı alt uzayı** span eder. Ama weight vektörleri
  **orthogonal olmak zorunda değil** (aynı alt uzayın başka bir bazı).
- **Nonlinear** hidden unit'lerle PCA'nın **nonlinear genellemesi** elde edilir.

#### Denoising autoencoder (DAE)

- Vincent et al., ICML 2008. Fikir: representation'lar **noise eklenmesine karşı robust** olmalı.
  - Input'ların rastgele bir alt kümesini belli bir olasılıkla **0'a** ata (input layer'da dropout'a benzer),
  - ya da **Gaussian additive noise** ekle.
- Reconstruction $\hat{x}$, noise ile bozulmuş $\tilde{x}$'ten hesaplanır; loss ise $\hat{x}$'i **noise'suz** $x$ ile karşılaştırır:

$$
\tilde{x} \sim q(\tilde{x} \mid x), \qquad \hat{x} = g_\phi(f_\theta(\tilde{x})), \qquad \mathcal{L} = \lVert x - \hat{x} \rVert^2
$$

- DAE input-output ilişkisini basitçe **ezberleyemez**.
- DAE, training verisinin **komşuluğundan** training verisinin üzerine bir projection öğrenir → **manifold** öğrenir.
  Bunu şöyle düşün: bozuk nokta manifold'dan biraz uzağa itilmiş bir nokta; DAE onu manifold'a geri çekmeyi öğreniyor.

![Denoising AE manifold öğrenir: bozulmuş noktaları veri manifold'una geri project eder](../../../DL/fig/l10_p012_1.png)

- **Öğrenilen filtreler** (Vincent et al.): noise'suz AE'nin filtreleri pek anlamlı değil (az anlamlı parametre).
  %25 ve %50 bozulmuş input ile eğitilen DAE'nin filtreleri kenar/stroke dedektörlerine benzer; güvenilir hesap için
  daha fazla **komşu bilgisine** ihtiyaç duyar, bu da daha anlamlı feature'lar demek.

#### Stacked autoencoders

- Ardışık hidden layer'ları **iteratif** eğit: **greedy layer-wise training** (her seferinde bir layer'ın AE'si).
- Eğitim bitince decoder'ı at, encoder'ı herhangi bir task için **featurizer** olarak kullan.
- O task'e göre eğitmeye devam edebilir, dondurup geri kalanı fine-tune edebiliriz.
- Slayttaki not: sparse code'lar ("çok sayıda sıfır içeren vektörler").

![Stacked AE: greedy layer-wise training, sonra encoder featurizer olarak](../../../DL/fig/l10_p013_1.png)

#### Deep autoencoders

- Hinton & Salakhutdinov (Science, 2006): yüz patch'leri için 30 boyutlu real-valued code çıkaran
  $625\,(25 \times 25) \to 2000 \to 1000 \to 500 \to 30$ autoencoder.
- Karşılaştırma: üst satır test setinden rastgele örnekler, orta satır 30-dim deep AE reconstruction'ları,
  alt satır 30-dim PCA reconstruction'ları. Deep AE çok daha net.

#### Diğer autoencoder'lar

- **Convolutional AE**: standart AE ile aynı fikir; encoding'de **convolution + pooling**, decoding'de
  **transposed convolution**.
- **Denoising convolutional AE**: conv AE + bozulmuş input.
- **Masked autoencoder (MAE)** (He et al., 2021): denoising AE'ye benzer, ama noise'u farklı ekler: image'ı patch'lere
  böl, patch'lerin büyük kısmını (ör. **%75**) **maskele/at**; encoder sadece görünür patch'leri görür, hafif bir decoder
  maskelenen patch'lerin piksellerini geri kurar. Amaç yine **reconstruction**; loss sadece maskelenen patch'lerde.
- **Sequence-to-sequence AE**: doğal dil cümleleri veya time series gibi sequence verisi için. Input dizisini
  **sabit boyutlu** bir vektöre encode edip yine orijinal diziye decode eder.
- **Contractive autoencoder** (Rifai et al., 2011):
  - Benzer iki input $x$ ve $x'$'in latent uzayda benzer code'lara ($h$ ve $h'$) map edilmesini zorlar.
    Benzer input: ör. aynı sahnenin farklı açıları.
  - Loss'ta ekstra bir regularization terimi:

$$
\mathcal{L} = \lVert x - \hat{x} \rVert^2 + \lambda \lVert J_h(x) \rVert_F^2, \qquad
\lVert J_h(x) \rVert_F^2 = \sum_{i,j} \left( \frac{\partial h_j(x)}{\partial x_i} \right)^2
$$

  - $J_h(x)$: $h$'nin $x$'e göre kısmi türevlerinden oluşan **Jacobian** matrisi.
  - Bu terim $h$ için daha küçük türevleri zorlar → $x$'teki küçük değişimler $h$'de küçük değişimlere yol açar.
  - Input'taki küçük değişimlerin latent uzayda yarattığı değişimleri cezalandırır → küçük varyasyonlara duyarsız,
    robust representation'lar.

MAE'nin resmî kodu: random masking (per-sample shuffle ile) ve sadece maskelenen patch'lerde MSE loss:

```python
    def random_masking(self, x, mask_ratio):
        """
        Perform per-sample random masking by per-sample shuffling.
        Per-sample shuffling is done by argsort random noise.
        x: [N, L, D], sequence
        """
        N, L, D = x.shape  # batch, length, dim
        len_keep = int(L * (1 - mask_ratio))
        
        noise = torch.rand(N, L, device=x.device)  # noise in [0, 1]
        
        # sort noise for each sample
        ids_shuffle = torch.argsort(noise, dim=1)  # ascend: small is keep, large is remove
        ids_restore = torch.argsort(ids_shuffle, dim=1)

        # keep the first subset
        ids_keep = ids_shuffle[:, :len_keep]
        x_masked = torch.gather(x, dim=1, index=ids_keep.unsqueeze(-1).repeat(1, 1, D))

        # generate the binary mask: 0 is keep, 1 is remove
        mask = torch.ones([N, L], device=x.device)
        mask[:, :len_keep] = 0
        # unshuffle to get the binary mask
        mask = torch.gather(mask, dim=1, index=ids_restore)

        return x_masked, mask, ids_restore
```

> Kaynak: [facebookresearch/mae — models_mae.py](https://github.com/facebookresearch/mae/blob/efb2a8062c206524e35e47d04501ed4f544c0ae8/models_mae.py#L123-L148) — facebookresearch/mae, `models_mae.py`

```python
    def forward_loss(self, imgs, pred, mask):
        """
        imgs: [N, 3, H, W]
        pred: [N, L, p*p*3]
        mask: [N, L], 0 is keep, 1 is remove, 
        """
        target = self.patchify(imgs)
        if self.norm_pix_loss:
            mean = target.mean(dim=-1, keepdim=True)
            var = target.var(dim=-1, keepdim=True)
            target = (target - mean) / (var + 1.e-6)**.5

        loss = (pred - target) ** 2
        loss = loss.mean(dim=-1)  # [N, L], mean loss per patch

        loss = (loss * mask).sum() / mask.sum()  # mean loss on removed patches
        return loss

    def forward(self, imgs, mask_ratio=0.75):
        latent, mask, ids_restore = self.forward_encoder(imgs, mask_ratio)
        pred = self.forward_decoder(latent, ids_restore)  # [N, L, p*p*3]
        loss = self.forward_loss(imgs, pred, mask)
        return loss, pred, mask
```

> Kaynak: [facebookresearch/mae — models_mae.py](https://github.com/facebookresearch/mae/blob/efb2a8062c206524e35e47d04501ed4f544c0ae8/models_mae.py#L198-L220) — facebookresearch/mae, `models_mae.py`

- `(loss * mask).sum() / mask.sum()`: görünür patch'ler loss'a girmiyor; yoksa model kolay işi (kopyalamayı) öğrenirdi.

Basit bir denoising AE iskeleti (Gaussian noise, MNIST boyutlarında):

```python
import torch
import torch.nn as nn

class DenoisingAE(nn.Module):
    def __init__(self, d_in=784, d_code=32):
        super().__init__()
        self.encoder = nn.Sequential(nn.Linear(d_in, 256), nn.ReLU(), nn.Linear(256, d_code))
        self.decoder = nn.Sequential(nn.Linear(d_code, 256), nn.ReLU(),
                                     nn.Linear(256, d_in), nn.Sigmoid())

    def forward(self, x):
        return self.decoder(self.encoder(x))

model = DenoisingAE()
opt = torch.optim.Adam(model.parameters(), lr=1e-3)

def train_step(x, noise_std=0.3):
    x_tilde = (x + noise_std * torch.randn_like(x)).clamp(0, 1)  # bozulmuş input
    x_hat = model(x_tilde)
    loss = nn.functional.mse_loss(x_hat, x)  # temiz x ile karşılaştır
    opt.zero_grad(); loss.backward(); opt.step()
    return loss.item()
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 10.3 Daha fazla self-supervision: pretext task'ler

- Reconstruction bir self-supervision biçimi; tek biçim değil. Unlabeled veriyi kullanmak için başka birçok
  **pretext task** var. Örn. image transformation'larını tahmin et / bozuk image'ı tamamla.
  1. Pretext task'i çözmek modelin **iyi feature'lar** öğrenmesini sağlar.
  2. Pretext task'in label'larını **otomatik** üretebiliriz.

| Pretext task | Ne yapılıyor? | Hipotez / sezgi |
|---|---|---|
| **Predicting rotations** (Gidaris et al., 2018) | Image'ı 0/90/180/270 derece döndür, hangi açı olduğunu sınıflandır | Model doğru açıyı ancak nesnenin bozulmamış hâlinin nasıl göründüğüne dair "visual commonsense"'e sahipse tanır |
| **Relative patch location** (Doersch et al., 2015) | Merkez patch ve 8 komşudan biri verilir; komşunun konumunu (8 sınıf) tahmin et | Parçaların birbirine göre yerini bilmek nesne yapısını anlamayı gerektirir |
| **Jigsaw puzzle** (Noroozi & Favaro, 2016) | 3×3 patch'i karıştır, hangi permütasyon olduğunu tahmin et | Parçaları birleştirmek nesne parçalarını tanımayı gerektirir |
| **Inpainting** (Pathak et al., 2016) | Eksik piksel bölgesini tahmin et | Boşluğu doldurmak için sahnenin semantiğini bilmek gerekir |
| **Image coloring** (Zhang et al., 2016) | Gri image'dan renkleri tahmin et | Çimin yeşil, gökyüzünün mavi olduğunu bilmek semantik bilgi ister |
| **Video coloring** (Vondrick et al., 2018) | Referans karenin renklerini gri hedef kareye kopyala | Videolarda renklerin zamansal tutarlılığı; renklendirmeyi öğrenmek, label olmadan bölge/nesne **takibini** öğretmeli |

- Video coloring detayı: hedef karedeki her piksel, referans karedeki piksellere **attention** benzeri bir benzerlikle
  bakar ve rengini oradan kopyalar. Yani renk, "hangi pikselin hangisine karşılık geldiğini" bulmanın yan ürünü;
  test zamanında aynı mekanizma renk yerine segmentation mask'i taşıyarak tracking yapar.

![Video coloring: referans kare, gri hedef kare ve tahmin edilen renkler](../../../DL/fig/l10_p028_1.png)

- Özet:
  - Pretext task'ler "visual common sense"'e odaklanır: rotation tahmini, inpainting, yeniden dizme, renklendirme.
  - Modeller, pretext task'leri çözebilmek için doğal image'lar hakkında iyi feature'lar (ör. bir nesne kategorisinin
    semantik representation'ı) öğrenmeye **zorlanır**.
  - Pretext task'lerin performansını önemsemeyiz; önemsediğimiz, öğrenilen feature'ların **downstream task**'lerde
    (classification, detection, segmentation) ne kadar işe yaradığıdır.
  - **Problemler**: 1) tek tek pretext task bulmak zahmetli, 2) öğrenilen representation'lar genel olmayabilir.

### 10.4 Daha genel bir pretext task: contrastive learning

- Fikir: aynı şeyin iki görünümünü (**positive pair**) embedding uzayında **yakınlaştır**, farklı şeyleri
  (**negative**) **uzaklaştır**.

![Contrastive learning: positive çiftleri çek, negatifleri it](../../../DL/fig/l10_p032_1.png)

#### Triplet loss

- **Anchor** $x^a$, **positive** $x^p$ (aynı sınıf/aynı nesne), **negative** $x^n$ (farklı):

$$
\mathcal{L} = \sum_{i}^{N} \left[ \lVert f(x_i^a) - f(x_i^p) \rVert_2^2 - \lVert f(x_i^a) - f(x_i^n) \rVert_2^2 + \alpha \right]_+
$$

- $[x]_+ = \max(0, x)$; $\alpha$ **margin**. Margin, modelin üçünü de eşit yapıp (hepsini aynı noktaya map edip)
  kısıtı bedavaya sağlamasını engeller. Sağlanmak istenen:

$$
\lVert f(x_i^a) - f(x_i^p) \rVert_2^2 + \alpha \le \lVert f(x_i^a) - f(x_i^n) \rVert_2^2
$$

- Güçlü (FaceNet, Schroff et al., 2015), ama iyi triplet'leri bulmak (**mining**) zor: kolay negatifler loss'a
  sıfır katkı yapar, çok zor negatifler training'i bozabilir.

```python
>>> triplet_loss = nn.TripletMarginLoss(margin=1.0, p=2, eps=1e-7)
>>> anchor = torch.randn(100, 128, requires_grad=True)
>>> positive = torch.randn(100, 128, requires_grad=True)
>>> negative = torch.randn(100, 128, requires_grad=True)
>>> output = triplet_loss(anchor, positive, negative)
>>> output.backward()
```

> Kaynak: [PyTorch — torch.nn.TripletMarginLoss](https://github.com/pytorch/pytorch/blob/5d419bd8ef3d7bcfc1016a30359137a8089f54f7/torch/nn/modules/loss.py#L1965-L1970) — pytorch/pytorch, `torch/nn/modules/loss.py` (docstring; yayımlanmış hâli: [docs.pytorch.org](https://docs.pytorch.org/docs/stable/generated/torch.nn.TripletMarginLoss.html))

- Dikkat: PyTorch'unki **karesiz** mesafe kullanır: $\max(d(a,p) - d(a,n) + \text{margin}, 0)$, batch ortalaması.

#### InfoNCE loss

- Bir $x$ (anchor), bir positive $x^+$ ve $N-1$ negative $x_j^-$; skor fonksiyonu $s(\cdot,\cdot)$:

$$
\mathcal{L} = -\mathbb{E}_X \left[ \log \frac{\exp\left(s(f(x), f(x^+))\right)}
{\exp\left(s(f(x), f(x^+))\right) + \sum_{j=1}^{N-1} \exp\left(s(f(x), f(x_j^-))\right)} \right]
$$

- Bu, **N-way softmax classifier için cross-entropy loss**'tur: $N$ örnek arasından positive olanı bul.
  Doğru sınıf hep positive. Yaygın adı **InfoNCE**.
- Neden "Info"? Oord et al. (2018), InfoNCE'yi minimize etmenin $x$ ile $x^+$ arasındaki **mutual information**'ın bir
  alt sınırını maksimize ettiğini gösterdi: $I(x; x^+) \ge \log N - \mathcal{L}$. Daha fazla negatif ($N$ büyük) →
  daha sıkı bound. Bu, "büyük batch / çok negatif" ihtiyacının teorik açıklaması.

#### SimCLR: a simple framework for contrastive learning

- Chen et al., ICML (PMLR) 2020.
- Skor fonksiyonu olarak **cosine similarity**: $s(u, v) = \dfrac{u^\top v}{\lVert u \rVert \lVert v \rVert}$.
- **Positive** örnekler **data augmentation** ile üretilir: random cropping, random color distortion, random blur.
- Pipeline: $x \to$ iki augmentation $\tilde{x}_i, \tilde{x}_j \to$ encoder $f$ (ResNet) $\to h \to$
  **projection head** $g$ (küçük MLP) $\to z$. Contrastive loss $z$ uzayında uygulanır; downstream'de $h$ kullanılır.
- Batch'te $N$ image → $2N$ view. Her view için positive'i diğer view, kalan $2(N-1)$ view negatif.
  **NT-Xent** (normalized temperature-scaled cross entropy):

$$
\ell_{i,j} = -\log \frac{\exp(\text{sim}(z_i, z_j)/\tau)}{\sum_{k=1}^{2N} \mathbb{1}_{[k \ne i]} \exp(\text{sim}(z_i, z_k)/\tau)},
\qquad \mathcal{L} = \frac{1}{2N} \sum_{k=1}^{N} \left[ \ell_{2k-1, 2k} + \ell_{2k, 2k-1} \right]
$$

  - $\tau$: temperature. $\mathbb{1}_{[k \ne i]}$: kendisiyle benzerlik paydadan çıkarılır.
- **Affinity matrix** bakışı: $2N \times 2N$ similarity matrisi $s_{i,j} = z_i^\top z_j / (\lVert z_i \rVert \lVert z_j \rVert)$;
  her satırın "classification label"'ı o view'ın eşi (köşegen değil, köşegene komşu hücre).

![SimCLR affinity matrix: 2N view, her satırın label'ı eşinin olduğu hücre](../../../DL/fig/l10_p038_1.png)

SimCLR resmî reposundaki loss (TensorFlow). `masks * LARGE_NUM` kendisiyle benzerliği eliyor:

```python
  # Get (normalized) hidden1 and hidden2.
  if hidden_norm:
    hidden = tf.math.l2_normalize(hidden, -1)
  hidden1, hidden2 = tf.split(hidden, 2, 0)
  batch_size = tf.shape(hidden1)[0]

  # Gather hidden1/hidden2 across replicas and create local labels.
  if tpu_context is not None:
    hidden1_large = tpu_cross_replica_concat(hidden1, tpu_context)
    hidden2_large = tpu_cross_replica_concat(hidden2, tpu_context)
    enlarged_batch_size = tf.shape(hidden1_large)[0]
    # TODO(iamtingchen): more elegant way to convert u32 to s32 for replica_id.
    replica_id = tf.cast(tf.cast(xla.replica_id(), tf.uint32), tf.int32)
    labels_idx = tf.range(batch_size) + replica_id * batch_size
    labels = tf.one_hot(labels_idx, enlarged_batch_size * 2)
    masks = tf.one_hot(labels_idx, enlarged_batch_size)
  else:
    hidden1_large = hidden1
    hidden2_large = hidden2
    labels = tf.one_hot(tf.range(batch_size), batch_size * 2)
    masks = tf.one_hot(tf.range(batch_size), batch_size)

  logits_aa = tf.matmul(hidden1, hidden1_large, transpose_b=True) / temperature
  logits_aa = logits_aa - masks * LARGE_NUM
  logits_bb = tf.matmul(hidden2, hidden2_large, transpose_b=True) / temperature
  logits_bb = logits_bb - masks * LARGE_NUM
  logits_ab = tf.matmul(hidden1, hidden2_large, transpose_b=True) / temperature
  logits_ba = tf.matmul(hidden2, hidden1_large, transpose_b=True) / temperature

  loss_a = tf.losses.softmax_cross_entropy(
      labels, tf.concat([logits_ab, logits_aa], 1), weights=weights)
  loss_b = tf.losses.softmax_cross_entropy(
      labels, tf.concat([logits_ba, logits_bb], 1), weights=weights)
  loss = loss_a + loss_b

  return loss, logits_ab, labels
```

> Kaynak: [google-research/simclr — objective.py, `add_contrastive_loss`](https://github.com/google-research/simclr/blob/383d4143fd8cf7879ae10f1046a9baeb753ff438/objective.py#L53-L88) — google-research/simclr (TF1 versiyonu), `objective.py`

- `logits_ab` köşegeni = positive çiftler; `logits_aa`/`logits_bb` = aynı augmentation tarafındaki negatifler.

#### SimCLR'ın değerlendirilmesi ve tasarım tercihleri

- **Linear evaluation**: feature encoder'ı ImageNet'in tamamında (label'sız) SimCLR ile eğit; encoder'ı **dondur**,
  üstüne label'lı veriyle **linear classifier** eğit. SimCLR, supervised ResNet-50'ye yaklaşan linear accuracy verdi
  (ResNet-50 (4×) ile %76.5 top-1).
- **Semi-supervised**: SimCLR ile eğitilen encoder'ı ImageNet label'larının sadece **%1 / %10**'u ile fine-tune et;
  az label ile çok güçlü sonuçlar.
- **Projection head**: linear / nonlinear projection head representation öğrenimini iyileştirir.
  - Olası açıklama: contrastive objective, downstream task'ler için faydalı bilgiyi atabilir. $z$ uzayı data
    transformation'larına **invariant** olacak şekilde eğitilir (ör. renk bilgisi kaybolur).
  - Projection head $g(\cdot)$ kullanılarak $h$ representation uzayında **daha fazla bilgi korunur**.
- **Büyük batch size kritik**: daha çok negatif = daha iyi. Ama büyük batch, backpropagation sırasında büyük memory
  ayak izi → ImageNet deneylerinde TPU'larda distributed training gerekti (batch 4096–8192).

### 10.5 Momentum contrastive learning (MoCo)

- He et al., CVPR 2020. Amaç: performansı koruyarak **verimli ölçeklenmek**.
- SimCLR çeşitli negatifler için büyük batch ister; büyük batch memory kısıtı yaratır, training'i yavaşlatır.
- MoCo: stabil **key** representation'ları üretmek için **momentum** tabanlı bir encoder kullanır; sonra negatif
  örneklerden oluşan dinamik bir **dictionary (queue)** kurar → devasa batch'e gerek kalmadan ölçeklenir. Dictionary
  büyük bir negatif havuzu tutar; contrastive learning için kritik.
- **Negatif queue'su**: önceki batch'lerde işlenmiş image'ların representation'larını saklayan bir **memory bank**.
  Yeni örnekler işlendikçe güncellenir (en eski batch çıkar, yenisi girer); hep taze negatifler var, zamanla daha büyük
  ve çeşitli bir negatif kümesi.
- İki encoder:
  - **Query encoder** $f_q$: training'de normal şekilde (gradient ile) güncellenir.
  - **Key encoder** $f_k$: **momentum** ile daha yavaş güncellenir. Bu yavaş güncelleme representation'ları zaman
    içinde stabil tutmanın anahtarı.

$$
\theta_k \leftarrow m\, \theta_k + (1 - m)\, \theta_q, \qquad m \in [0, 1),\ \text{tipik } m = 0.999
$$

- Neden momentum önemli? Key encoder çok hızlı değişirse queue'daki eski key'ler ile yeni key'ler farklı
  encoder'lardan gelmiş olur, tutarsızlaşır, öğrenme bozulur. Momentum → daha pürüzsüz, tutarlı training.
- Bunu şöyle düşün: key encoder "yavaş hareket eden bir gözlemci"; anahtar feature'ları hızla fikir değiştirmeden takip eder.

#### MoCo adım adım

1. Bir image'ı augment edip iki view üret: **query** ve **key**.
2. Query'yi query encoder'dan geçir: embedding $q$.
3. Key'i (momentum tabanlı) key encoder'dan geçir: $k_+$. Bu encoder daha yavaş değişir.
4. Query representation'ını hem key'le (positive çift) hem de queue'daki negatiflerle ($k_1, \dots, k_K$) karşılaştır:

$$
\mathcal{L}_q = -\log \frac{\exp(q \cdot k_+ / \tau)}{\exp(q \cdot k_+ / \tau) + \sum_{i=1}^{K} \exp(q \cdot k_i / \tau)}
$$

   Query ile key (positive) benzerliğini maksimize, query ile tüm negatiflerin benzerliğini minimize et.
5. Sadece $f_q$ gradient ile güncellenir; $f_k$ momentum ile; $k_+$ queue'ya eklenir, en eski batch çıkarılır.

Paper'daki Algorithm 1 (PyTorch tarzı pseudocode):

```python
# f_q, f_k: encoder networks for query and key
# queue: dictionary as a queue of K keys (CxK)
# m: momentum
# t: temperature
f_k.params = f_q.params # initialize
for x in loader: # load a minibatch x with N samples
    x_q = aug(x) # a randomly augmented version
    x_k = aug(x) # another randomly augmented version
    q = f_q.forward(x_q) # queries: NxC
    k = f_k.forward(x_k) # keys: NxC
    k = k.detach() # no gradient to keys
    # positive logits: Nx1
    l_pos = bmm(q.view(N,1,C), k.view(N,C,1))
    # negative logits: NxK
    l_neg = mm(q.view(N,C), queue.view(C,K))
    # logits: Nx(1+K)
    logits = cat([l_pos, l_neg], dim=1)
    # contrastive loss, Eqn.(1)
    labels = zeros(N) # positives are the 0-th
    loss = CrossEntropyLoss(logits/t, labels)
    # SGD update: query network
    loss.backward()
    update(f_q.params)
    # momentum update: key network
    f_k.params = m*f_k.params+(1-m)*f_q.params
    # update dictionary
    enqueue(queue, k) # enqueue the current minibatch
    dequeue(queue) # dequeue the earliest minibatch
```

> Kaynak: [He et al., *Momentum Contrast for Unsupervised Visual Representation Learning*, Algorithm 1](https://arxiv.org/pdf/1911.05722v3) — arXiv:1911.05722v3 (uyarlanmıştır: PDF'ten kopyalanırken kaybolan döngü girintisi eklendi)

- `labels = zeros(N)`: positive hep 0. sütunda (`l_pos` başa konmuş). Yine "N-way" (burada $1+K$-way) sınıflandırma.

Momentum update ve InfoNCE'nin gerçek PyTorch implementasyonu (MoCo v3 reposu):

```python
    @torch.no_grad()
    def _update_momentum_encoder(self, m):
        """Momentum update of the momentum encoder"""
        for param_b, param_m in zip(self.base_encoder.parameters(),
                                    self.momentum_encoder.parameters()):
            param_m.data = param_m.data * m + param_b.data * (1. - m)

    def contrastive_loss(self, q, k):
        # normalize
        q = nn.functional.normalize(q, dim=1)
        k = nn.functional.normalize(k, dim=1)
        # gather all targets
        k = concat_all_gather(k)
        # Einstein sum is more intuitive
        logits = torch.einsum('nc,mc->nm', [q, k]) / self.T
        N = logits.shape[0]  # batch size per GPU
        labels = (torch.arange(N, dtype=torch.long) + N * torch.distributed.get_rank()).cuda()
        return nn.CrossEntropyLoss()(logits, labels) * (2 * self.T)
```

> Kaynak: [facebookresearch/moco-v3 — moco/builder.py](https://github.com/facebookresearch/moco-v3/blob/c349e6e24f40d3fedb22d973f92defa4cedf37a7/moco/builder.py#L57-L73) — facebookresearch/moco-v3, `moco/builder.py` (uyarlanmıştır: `zip(...)` satırı uzunluk için bölündü). Not: MoCo v3 queue kullanmaz, negatifler batch'ten gelir; v1/v2 queue mantığı yukarıdaki Algorithm 1'de.

#### MoCo v2

- SimCLR ve MoCo fikirlerinin hibriti (Chen et al., 2020):
  - SimCLR'dan: **nonlinear projection head** ve **güçlü data augmentation** (blur dahil).
  - MoCo'dan: çok sayıda negatifle eğitime izin veren **momentum güncellenen queue** (TPU gerekmez!).

#### SimCLR vs MoCo vs MoCo v2

- Nonlinear projection head ve güçlü data augmentation contrastive learning için **kritik**.
- Mini-batch size'ı negatif sayısından **ayırmak** (decouple), MoCo v2'nin SimCLR'ı **çok daha küçük batch** ile
  geçmesini sağlar (256 vs 8192).
- Hepsi çok daha küçük memory ayak iziyle. (Slayttaki tabloda "end-to-end" = SimCLR.)

| | SimCLR | MoCo | MoCo v2 |
|---|---|---|---|
| Negatifler nereden? | Aynı batch | Queue (önceki batch'ler) | Queue |
| Key encoder | Aynı encoder | Momentum encoder | Momentum encoder |
| Projection head | Nonlinear MLP | Linear | Nonlinear MLP |
| Augmentation | Güçlü (crop, color, blur) | Daha zayıf | Güçlü |
| Batch ihtiyacı | Çok büyük (4096–8192, TPU) | 256 | 256 |

### 10.6 Diğer örnekler

#### Contrastive predictive coding (CPC)

- Oord et al., 2018. Sequence (audio, text, image patch dizisi) üzerinde:
  1. Dizideki tüm örnekleri vektörlere encode et: $z_t = g_{\text{enc}}(x_t)$.
  2. Context'i (ör. dizinin ilk yarısı) bir **autoregressive** model ($g_{\text{ar}}$, ör. GRU) ile context code $c_t$'ye özetle.
  3. Context $c_t$ ile gelecek code $z_{t+k}$ arasında, **zamana bağlı skor fonksiyonu** ile InfoNCE loss hesapla:

$$
s_k(z_{t+k}, c_t) = z_{t+k}^\top W_k\, c_t
$$

  - $W_k$: her adım sayısı $k$ için ayrı, eğitilebilir matris.
- Rolleri: ilk yarı (context) **anchor**, dizinin gerçek ikinci yarısı **positive**; **negatifler** ise başka
  dizilerden/örneklerden rastgele alınan code'lar. Model, $c_t$'den gerçek geleceği yanlış "gelecek"lerden ayırt etmeyi öğrenir.

![CPC: encoder, autoregressive context ve gelecek code'larla InfoNCE](../../../DL/fig/l10_p048_1.png)

#### CLIP: image ile doğal dil cümleleri arasında contrastive learning

- Lecture 9'daki CLIP'in bu bağlamdaki yeri: image-text çiftleri için InfoNCE.
- Zero-shot classification: problemindeki tüm sınıfları al, her birinden bir caption oluştur ("a photo of a {class}"),
  image'a en yakın caption'ı bul. **"No training"** (o task için).

![CLIP: contrastive pretraining ve caption'lardan zero-shot classifier](../../../DL/fig/l10_p049_1.png)

#### DenseCL: piksel bazlı feature descriptor'lar üzerinde contrastive learning

- MoCo v2'ye dayanır. Sadece image seviyesinde **tek global positive** yerine, **dense** (patch seviyesi) bir
  contrastive loss ekler. Her patch için:
  - **Positive** çiftler: aynı image'ın iki augmented view'ındaki **karşılık gelen** patch'ler.
  - **Negative** çiftler: başka konumlardan ya da başka image'lardan (momentum queue'dan) patch'ler.
- Detection ve segmentation gibi dense task'ler için daha uygun feature'lar.

#### DINO (self-distillation with no labels)

- Caron et al. (Meta), 2021. **Contrastive değil.**
- Bir **student** network'ü, bir **teacher** network'ün (tamamen aynı mimari) output olasılık dağılımına uymaya zorla:
  - İkisi de aynı image'ın **farklı augmented view**'larını görür.
  - Teacher, student'ın **exponential moving average** (EMA)'ı ile "eğitilir" (gradient almaz):

$$
\theta_t \leftarrow \lambda\, \theta_t + (1 - \lambda)\, \theta_s
$$

  - Loss: $\mathcal{L} = -\sum_k P_t(x_1)_k \log P_s(x_2)_k$ (teacher dağılımı ile student dağılımı arasında cross-entropy).
- **Negatif örnek yok.** Positive: teacher'ın image'ın bir view'ı üzerindeki output dağılımı.
- Teacher'ın weight'leri her zaman geçmiş tüm student weight'lerinin ağırlıklı ortalaması (başta yakın geçmişe daha
  ağırlıklı, sonda momentum → 1 olduğundan neredeyse donmuş).
- Collapse'ı (her şeyi aynı vektöre map etme) önleyen ek hileler (paper): teacher output'una **centering**
  (ortalamayı çıkar) ve düşük temperature ile **sharpening**.
- Bunu şöyle düşün: bir tavşan (student) bir kaplumbağayı (teacher) yakalamaya çalışıyor. Kaplumbağa kendi başına
  hiç koşmuyor; sadece tavşan bir adım attığında biraz ilerliyor. Kaplumbağa hep biraz önde ve yavaş hareket ettiği
  için tavşan koşu tekniğini sürekli geliştirmek zorunda kalıyor ve hiçbir zaman önemsiz bir çözüme çökmüyor.

![DINO: student ve EMA teacher, farklı view'lar, negatif yok](../../../DL/fig/l10_p051_1.png)

### Sık yapılan hatalar / sınav tuzakları

- **Linear AE = PCA** derken: aynı **alt uzayı** span eder, ama weight'ler orthogonal ya da principal component'lerle
  aynı olmak zorunda değil.
- **DAE'de loss'u bozuk input'a göre hesaplamak**: hedef her zaman **temiz** $x$.
- **MAE'de loss görünür patch'lerde de hesaplanır** sanmak: sadece maskelenenlerde.
- **Contractive AE'nin cezası output'un değil**, code $h$'nin input'a göre Jacobian'ının normu.
- **Pretext task performansı amaç değil**: önemli olan downstream task'teki representation kalitesi.
- **InfoNCE = N-way cross-entropy**: doğru "sınıf" positive örnek; negatif sayısı arttıkça bound sıkılaşır.
- **SimCLR'da downstream için $z$ kullanmak**: $h$ (projection head öncesi) kullanılır.
- **MoCo'da key encoder'a gradient akıtmak**: key encoder sadece momentum ile güncellenir (`k.detach()`).
- **MoCo v2'nin avantajı** batch size ile negatif sayısının ayrılması; "daha büyük batch" değil.
- **DINO contrastive sanmak**: negatif yok, self-distillation; teacher EMA ile güncellenir.

### Endüstride

- **Pretrained backbone'lar**: endüstride çoğu vision pipeline'ı ImageNet-supervised yerine self-supervised
  pretrained backbone'larla (DINOv2, MAE, CLIP/SigLIP) başlar; `timm` ve Hugging Face `transformers` üzerinden yüklenir.
- **Embedding ve arama**: contrastive embedding'ler image/text arama, deduplication (near-duplicate tespiti) ve
  recommendation'da kullanılır; vektörler FAISS, Milvus, pgvector gibi vector store'lara konur.
- **Az label'lı ortamlar**: medikal görüntü, endüstriyel kalite kontrol, uydu görüntüsü: domain verisiyle
  self-supervised pretraining + az sayıda label ile fine-tuning standart tarif.
- **Anomaly detection**: autoencoder reconstruction error'u, log/sensör/işlem verisinde anomali skoru olarak
  yaygın; data engineering tarafında streaming metriklere uygulanır.
- **Metric learning**: yüz tanıma, ürün eşleştirme gibi işler triplet / contrastive loss ile eğitilir
  (`pytorch-metric-learning` kütüphanesi, hard negative mining yardımcılarıyla).

### Kaynaklar

- Vincent, P., Larochelle, H., Bengio, Y., Manzagol, P.-A. (2008). *Extracting and Composing Robust Features with Denoising Autoencoders.* ICML 2008. [PDF](https://www.cs.toronto.edu/~larocheh/publications/icml-2008-denoising-autoencoders.pdf)
- Hinton, G. E., Salakhutdinov, R. R. (2006). *Reducing the Dimensionality of Data with Neural Networks.* Science 313(5786), 504–507. [doi:10.1126/science.1127647](https://doi.org/10.1126/science.1127647)
- Rifai, S. et al. (2011). *Contractive Auto-Encoders: Explicit Invariance During Feature Extraction.* ICML 2011. [PDF](https://icml.cc/2011/papers/455_icmlpaper.pdf)
- He, K. et al. (2021). *Masked Autoencoders Are Scalable Vision Learners.* [arXiv:2111.06377](https://arxiv.org/abs/2111.06377)
- Gidaris, S., Singh, P., Komodakis, N. (2018). *Unsupervised Representation Learning by Predicting Image Rotations.* [arXiv:1803.07728](https://arxiv.org/abs/1803.07728)
- Doersch, C., Gupta, A., Efros, A. A. (2015). *Unsupervised Visual Representation Learning by Context Prediction.* [arXiv:1505.05192](https://arxiv.org/abs/1505.05192)
- Noroozi, M., Favaro, P. (2016). *Unsupervised Learning of Visual Representations by Solving Jigsaw Puzzles.* [arXiv:1603.09246](https://arxiv.org/abs/1603.09246)
- Pathak, D. et al. (2016). *Context Encoders: Feature Learning by Inpainting.* [arXiv:1604.07379](https://arxiv.org/abs/1604.07379)
- Zhang, R., Isola, P., Efros, A. A. (2016). *Colorful Image Colorization.* [arXiv:1603.08511](https://arxiv.org/abs/1603.08511)
- Vondrick, C. et al. (2018). *Tracking Emerges by Colorizing Videos.* [arXiv:1806.09594](https://arxiv.org/abs/1806.09594)
- Schroff, F., Kalenichenko, D., Philbin, J. (2015). *FaceNet: A Unified Embedding for Face Recognition and Clustering.* [arXiv:1503.03832](https://arxiv.org/abs/1503.03832)
- Oord, A. van den, Li, Y., Vinyals, O. (2018). *Representation Learning with Contrastive Predictive Coding.* [arXiv:1807.03748](https://arxiv.org/abs/1807.03748)
- Chen, T., Kornblith, S., Norouzi, M., Hinton, G. (2020). *A Simple Framework for Contrastive Learning of Visual Representations (SimCLR).* [arXiv:2002.05709](https://arxiv.org/abs/2002.05709)
- He, K., Fan, H., Wu, Y., Xie, S., Girshick, R. (2020). *Momentum Contrast for Unsupervised Visual Representation Learning (MoCo).* [arXiv:1911.05722](https://arxiv.org/abs/1911.05722)
- Chen, X., Fan, H., Girshick, R., He, K. (2020). *Improved Baselines with Momentum Contrastive Learning (MoCo v2).* [arXiv:2003.04297](https://arxiv.org/abs/2003.04297)
- Wang, X. et al. (2021). *Dense Contrastive Learning for Self-Supervised Visual Pre-Training (DenseCL).* [arXiv:2011.09157](https://arxiv.org/abs/2011.09157)
- Caron, M. et al. (2021). *Emerging Properties in Self-Supervised Vision Transformers (DINO).* [arXiv:2104.14294](https://arxiv.org/abs/2104.14294)
- Radford, A. et al. (2021). *Learning Transferable Visual Models From Natural Language Supervision (CLIP).* [arXiv:2103.00020](https://arxiv.org/abs/2103.00020)
