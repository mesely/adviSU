---
course: DL
course_title: "Deep Learning"
title: "Lecture 1 — Introduction: ders, bağlam ve deep learning'in kısa tarihi"
language: tr
source: DL/01_introduction.md
covers:
  - "Ders lojistiği: kapsam, kaynak kitaplar, notlandırma, proje, haftalık plan"
  - "Context: AI ⊃ Machine Learning ⊃ Neural Networks ⊃ Deep Learning; learning türleri"
  - "Deep learning'in tarihi: McCulloch–Pitts (1943) → Perceptron → AI winter'lar → MLP + backprop → CNN → ImageNet → AlexNet (2012)"
  - "Neden 2012'de patladı: hardware + data + algorithms"
  - "Deep learning neden bu kadar popüler (compositionality, end-to-end learning) ve hâlâ çözülmemiş problemleri"
  - "Kütüphaneler, dergiler ve konferanslar"
sections:
  - {line: 42, title: "1.1 Ders lojistiği (CS 415, Fall 2025-2026)"}
  - {line: 120, title: "1.2 Context: AI, ML ve DL nerede duruyor?"}
  - {line: 165, title: "1.3 Deep learning nedir?"}
  - {line: 172, title: "1.4 Kısa tarihçe"}
  - {line: 343, title: "1.5 Neden o zaman oldu? 1998 → 2012 arasında ne değişti?"}
  - {line: 354, title: "1.6 Hype"}
  - {line: 367, title: "1.7 Neden bu kadar popüler?"}
  - {line: 396, title: "1.8 Her şey mükemmel mi? Hayır"}
  - {line: 403, title: "1.9 Ne tür deep network'ler var?"}
  - {line: 416, title: "1.10 Yazılım kütüphaneleri"}
  - {line: 489, title: "1.11 State of the art'ı takip etmek"}
  - {line: 495, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 504, title: "Endüstride"}
  - {line: 510, title: "Kaynaklar"}
---

## Lecture 1 — Introduction: ders, bağlam ve deep learning'in kısa tarihi

**Bu bölümde:**

- Ders lojistiği: kapsam, kaynak kitaplar, notlandırma, proje, haftalık plan
- Context: AI ⊃ Machine Learning ⊃ Neural Networks ⊃ Deep Learning; learning türleri
- Deep learning'in tarihi: McCulloch–Pitts (1943) → Perceptron → AI winter'lar → MLP + backprop → CNN → ImageNet → AlexNet (2012)
- Neden 2012'de patladı: hardware + data + algorithms
- Deep learning neden bu kadar popüler (compositionality, end-to-end learning) ve hâlâ çözülmemiş problemleri
- Kütüphaneler, dergiler ve konferanslar

### 1.1 Ders lojistiği (CS 415, Fall 2025-2026)

- **Ders koordinatörü:** Prof. Erchan Aptoula (VPA Lab). Uzmanlığı image processing ve computer vision, özellikle satellite image'lar. TA'lara ofis saati için e-posta ile randevu alınır.
- **Catalog description:** Artificial Neural Network'lerin teorisi ve temelleri; single & multi-layer perceptron'lar ve deep learning mimarileri (convolutional neural network'ler, recurrent network'ler, autoencoder'lar, GAN'lar, transformer'lar).
- Graduate öğrenciysen CS415'ten çekil, CS515'e git.
- Neden "introduction"? Çünkü buradaki konuların çoğu tek başına bir dönemlik ders olabilir.
- Ders haritası (slayttaki "path"ler):

| Path | Dersler |
|---|---|
| Temel | CS412 ML → CS415 IDL |
| Text path | CS445 NLP (fall), DSA455? LLMs (spring) |
| Vision path | CS419 DIP (fall), EE417 CV (spring) |
| Graphs | CS414 Network Science |

#### Kitaplar (hepsi ücretsiz)

- **Ana kitap:** Zhang et al., *Dive into Deep Learning* — [d2l.ai](https://d2l.ai/). Sitesinde çalışmaya hazır bir sürü Jupyter notebook var.
- Ek okuma:
  - S. J. D. Prince, *Understanding Deep Learning* — [udlbook.github.io/udlbook](https://udlbook.github.io/udlbook/)
  - M. Nielsen, *Neural Networks and Deep Learning* — [neuralnetworksanddeeplearning.com](http://neuralnetworksanddeeplearning.com/)
  - Goodfellow, Bengio, Courville, *Deep Learning* — [deeplearningbook.org](https://www.deeplearningbook.org/)

#### Önkoşul, iletişim, lab

- Resmi önkoşul: DSA210 ya da hoca onayı. Gayriresmi: linear algebra, calculus, probability; tüm programlama Python ile.
- Bütün iletişim SUcourse+ üzerinden. Özel konular için önce TA'lar, çözülmezse ders koordinatörü.
- Lab session'lar konu birikimine göre haftalık ya da iki haftada bir; **notlandırılmaz**.

#### Notlandırma

| Bileşen | Ağırlık | Detay |
|---|---|---|
| Take-home assignments | %30 | Muhtemelen 2 tane: programlama, matematik, design soruları |
| Semester project | %36 | proposal %5, progress report %6, final report %15, presentation %10 |
| 2 midterm | %34 | Sınıfta, closed-book, çoğunlukla design soruları (bilgisayar/programlama yok). Her biri için tek make-up, sadece resmi mazeretle |

#### Dönem projesi

- Amaç: deep learning algoritmalarını **zorlu** problemlere uygulamak (rakam ya da kedi/köpek tanıma değil). Dataset ve yarışma bol; seni ilgilendiren bir konu/challenge/yayınlanmış çalışma seç. Veri tipinde kısıt yok.
- Orijinal çözüm beklenmiyor (çıkarırsan konferans/dergiye gönder). Ama problemi **kapsamlı** keşfetmen bekleniyor: related work, **ablation study** vb.
- Seçenekler:
  - Bilinen bir yaklaşımı yeni dataset(ler)e uygula.
  - Deep learning yaklaşımlarını yeni şekilde birleştir.
  - Mevcut yaklaşımları performans için tweak et.
  - Ya da hocanın vereceği konulardan birini seç.
- Grup ya da bireysel. Teslimler:
  - **Proposal:** kapsam, challenge, mevcut yaklaşımlar, dataset(ler), denenecek yöntemler, performans ve başarı metrikleri.
  - **Progress report** (sayfa sınırı yok): şimdiye kadarki ilerleme ve sonraki aşamalar.
  - **Final report** (son ders haftası): LaTeX, IEEE conference template, çift kolon, en az 6 sayfa. Problem (context, mevcut çözümler, challenge), yaklaşım (diyagram + matematik), sonuçlar (tüm deneyler, tartışma, qualitative + quantitative sonuçlar, ablation study) ve grup içi iş bölümü.
  - **Presentation:** önceden kaydedilmiş video ya da (grup sayısı azsa) sınıfta.

#### Devam, gecikme, itiraz, diğer kurallar

- **Attendance:** derslerin ya da lab'lerin imza toplamalarının 1/3'ünü kaçırırsan not NA. Mazeretsiz bir midterm'i kaçırırsan da NA. Devam işleriyle TA ilgilenir.
- **Late day policy:** öğrenci başına 48 "bedava" gecikme saati, sadece take-home assignment'lar için. Süre bir sonraki tam saate yuvarlanır (10 dk gecikme = 1 saat). 48 saatten sonrası kabul edilmez.
- **Regrade:** TA'ya başvurulur, ama notlandırılan birimin **tamamı** yeniden okunur. Not açıklandıktan sonra en geç 3 gün.
- Kopya şüphesinde hoca sözlü sınav yapabilir. Derste söylenen karar/duyuru/değişikliklerden öğrenci sorumludur; resmi e-posta ve SUcourse+ takip edilmeli. Extra credit yok. Referans mektubu sadece dersi "A" ile geçenlere.

#### Haftalık plan (tentative)

| Hafta | Konu | Teslim |
|---|---|---|
| 1 | Introduction, multivariate gradients, optimization, algebra recall | |
| 2 | Perceptron ve sınırları | Add/drop; proje konuları açıklanır |
| 3 | Feedforward network'ler ve backpropagation | HW1 |
| 4 | Convnets – I | Proposal |
| 5 | Convnets – II | |
| 6 | Midterm #1 | |
| 7 | Sequence learning: RNN, GRU, LSTM | |
| 8 | Attention ve transformer'lar | Progress report |
| 9 | Large language models | |
| 10 | Representation learning: self-supervision, unsupervised learning | HW2 |
| 11 | Generative deep learning: VAE, GAN, diffusion | |
| 12 | Midterm #2 | Presentation |
| 13 | Deep reinforcement learning | Final report |
| 14 | Graph neural network'ler; guest lecture, kalan konular | |

### 1.2 Context: AI, ML ve DL nerede duruyor?

- İç içe kümeler gibi düşün: **Artificial Intelligence** (CS404) ⊃ **Machine Learning** (CS412) ⊃ **Deep Learning** (CS415).
  - AI'ın ML olmayan tarafı: genetic algorithms, search algorithms, A*, heuristics, MinMax, logic, concept learning.
  - ML: SVM, decision trees, kNN, K-means; supervised / unsupervised / reinforcement learning.
  - DL: CNN, LSTM, ViT, LLM.

#### AI'ın 7 hedefi

- Perception, Reasoning, Control/motion/manipulation, Planning/scheduling, Communication, Creativity, **Learning** (yani machine learning).

#### Machine learning tanımları

- "Bilgisayarlara açıkça programlanmadan öğrenme yeteneği veren çalışma alanı" — Arthur Samuel (1959'a atfedilir).
- "Verideki pattern'leri otomatik bulan ve bu pattern'leri gelecekteki veriyi ya da ilgilenilen başka sonuçları tahmin etmek için kullanan algoritmalar" — Kevin Murphy.
- "Bir task'taki performansını experience ile artıran algoritmalar" — Tom Mitchell.

#### Learning türleri

- **Supervised learning:**
  - classification: bu e-posta spam mi?
  - regression: yarın sıcaklık kaç olacak?
  - tagging: bu resimde hangi hayvanlar var? (multi-label)
  - search (ranking, retrieval)
  - recommender systems (kişiselleştirilmiş search)
  - sequence learning (seq2seq, text-to-speech, ...)
- **Unsupervised ve self-supervised learning:** clustering vb.
- **Reinforcement learning.**
- Slayttaki "pasta" sorusu, Yann LeCun'un meşhur benzetmesi: pastanın kendisi (gövdesi) **self-supervised / unsupervised learning**, üstündeki krema **supervised learning**, en tepedeki kiraz (çilek) ise **reinforcement learning**.
  - Bunu şöyle düşün: bir modelin öğrendiği bilginin büyük kısmı etiketsiz veriden gelir (her örnek binlerce bit sinyal taşır); etiketler biraz daha bilgi ekler, RL'deki tek sayılık reward ise en az bilgiyi taşır. Yani "asıl yemek" etiketsiz veriden öğrenmektir.

#### Nasıl öğreniriz? (ML yaklaşımları)

| Yaklaşım | İlham / fikir |
|---|---|
| Neural networks | Beyin |
| Evolutionary (genetic) algorithms | Evrim |
| Support vector machines | Margin maximization |
| Decision trees ve ensembles | Ağaçlar |
| Bayesian (ve istatistiksel) yöntemler | Bayes teoremi |
| Reinforcement learning | Q-learning |
| Symbolic learning | Kurallar, çok kural |

- Bu dersin tamamı ML'in **belirli bir türü** hakkında: neural network'ler.

### 1.3 Deep learning nedir?

- "Deep learning, çeşitli eğitim yöntemleriyle çok katmanlı neural network'leri içeren bir algoritma ailesidir." — Wikipedia
- "Deep learning = bilinen algoritmalar + hesaplama gücü + büyük veri." — anonim
- LeCun, Bengio ve Hinton (Nature, 2015): deep learning, birden çok processing layer'dan oluşan modellerin veriyi **birden çok soyutlama seviyesinde** temsil etmeyi (representation) öğrenmesini sağlar.
  - Hinton (University of Toronto), Bengio (University of Montreal), LeCun (NYU, Meta). Üçü 2018 Turing Award'unu aldı.

### 1.4 Kısa tarihçe

#### McCulloch & Pitts (1943)

- Neural network'ün ilk matematiksel modeli. Nöral aktivite **logic gate**'ler ile modellenir.
- Binary input'lar ve binary output'lu nöron: input'ların toplamı bir **threshold**'u geçiyor mu, ona bakar.

$$
y = \begin{cases} 1 & \text{eğer } \sum_{k} x_k \ge \theta \\ 0 & \text{aksi halde} \end{cases}
$$

- $x_k \in \{0,1\}$ input'lar, $\theta$ threshold. Ağırlık yok, öğrenme yok; sadece sabit bir mantık devresi.
- Anekdot: 1935'te 12 yaşındaki Walter Pitts zorbalardan kaçıp kütüphaneye saklanır; üç gün orada kalıp yaklaşık 2000 sayfalık *Principia Mathematica*'yı okur, kitapta hatalar bulur ve yazarı Bertrand Russell'a mektup yazar. Russell çocuğun yaşını öğrenince hayran kalır.
- Beyin bilgisi: beynin tek bir "blok" değil, yaklaşık 86 milyar küçük birimden (nöron) oluştuğunun anlaşılması (neuron doctrine) perceptron fikrini de motive etti.

#### Rosenblatt — Perceptron (1958)

- **Amaç:** eğer varsa, training data üzerinde **sıfır classification error** veren hyperplane'i bulmak.
- Binary classification için iteratif bir algoritma: rastgele bir $\mathbf{w}$ ile başlar; output yanlış işaretliyse hyperplane'i doğru yöne biraz kaydırır.

$$
\hat{y} = \operatorname{step}\Big(w_0 + \sum_{k=1}^{n} w_k x_k\Big)
$$

- $w_0$ bias, $w_k$ ağırlıklar, $\operatorname{step}(z) = 1$ eğer $z \ge 0$, değilse $0$ (ya da $\pm 1$).
- McCulloch–Pitts'ten farkı: **ağırlıklar var ve veriden öğreniliyor**.

![Perceptron: iki sınıfı ayıran doğrusal karar sınırı (hyperplane)](../../../DL/fig/l01_p021_1.png)

- Perceptron'un ayrıntısı Lecture 3'te.

#### Hubel & Wiesel (1959)

- Kedinin görsel korteksinde (striate cortex) tek tek nöronların **receptive field**'larını incelediler (1981 Nobel).
- Bulgular:
  - **Tüm hücreler aynı değil:** bazıları belli bir açıdaki kenara (edge orientation), bazıları hareket yönüne tepki veriyor (simple cells vs complex cells).
  - **Yön (direction) ve değişim (change)** kritik: hücreler sabit ışığa değil, kenar ve harekete tepki veriyor.
- Bunu şöyle düşün: görme sistemi fotoğrafı piksel piksel ezberlemiyor; önce kenarları, sonra köşeleri, sonra şekilleri yakalayan bir hiyerarşi kuruyor. CNN'lerin fikri buradan doğdu.

#### Minsky & Papert ve ilk AI winter (1969)

- *Perceptrons: an introduction to Computational Geometry* kitabı: perceptron'lar sadece **linearly separable** fonksiyonları temsil edebilir; mesela **XOR**'da başarısız olurlar.
- Mantık: CPU'ların sürekli hesapladığı basit bir XOR'u bile temsil edemiyorsa, beynin üst düzey soyut işlemlerini nasıl temsil edecek?
- Sonuçlar yanlışlıkla "bu yoldan daha fazla ilerleme mümkün değil" diye yorumlandı; ilgi azaldı → **ilk AI winter**.
- Not: Minsky ile Rosenblatt çocukluk tanıdığıydı (aynı lisede okudular).

#### Knowledge-based (expert) systems (1970'ler–1980'ler)

- **DENDRAL** (proje 1965'te başladı): mass spectrometry verisinden molekül yapısı çıkarımı.
- **MYCIN:** kan enfeksiyonlarını teşhis edip antibiyotik önerir.
- **R1 / XCON** (1982): müşteri siparişlerine göre bilgisayar sistemi konfigüre eder; DEC'e yılda yaklaşık 40 milyon dolar tasarruf sağladı.

#### İkinci AI winter (1980'lerin sonu – 1990'ların başı)

- Knowledge-based sistemler de o dönemde vaat ettiklerini veremedi:
  - Geliştirmesi ve bakımı ciddi manuel emek istiyordu.
  - Deterministic kurallar **uncertainty**'yi ele alamıyordu.
- AI başka alanlardan beslenmeye başladı:
  - Probability'den Bayes kuralı, statistics'ten stochastic descent, economics'ten game theory, neuroscience'tan neural network'ler, operations research'ten integer programming.
- AI daha matematiksel oldu, istatistiksel titizlik yerleşti. 70'ler-80'lerde bir **paradigm shift** yaşandı: ML = calculus + linear algebra + probability + statistics + optimization + computer science + ilgilenilen domain.

#### Traditional programming vs machine learning

- **Traditional programming (1980'lere kadar):** Data + Program → Computer → Output.
  - Çözüm #1: expert systems / decision support systems.
    1. Deneyimli uzmanları bir odaya topla.
    2. Sahneleri (durumları) betimleyen belirleyici faktörleri/kuralları düşünsünler.
    3. Kuralları yaz ve verilen input'a uygula.
  - Örnek: "43 yaşında, çalışıyor, borcu yok, öğrenci değil" → kurallar ("öğrenci mi? çalışıyor mu?") → "kredi ver".
  - Soru: uzmanların bilgisini bir modele aktarmanın en iyi yolu ne?
- **Machine learning (1980'ler ve sonrası):** Data + Output → Computer → Program.
  - Çözüm #2: veriyi etiketle (annotate) ve öğren.
  - Uzmanlar kararlarını hangi faktörün nasıl etkilediğini **açıklamakta** zorlanır, ama bir karar/etiket/cevap **vermek** onlar için çok kolaydır.
  - Model kuralları ("borcu var mı? yaşı 30'dan büyük mü? 10 yıldan fazla mı çalışıyor?") etiketli örneklerden kendisi çıkarır. Uzman bilgisini böyle yakalarsın.
  - Bunu şöyle düşün: usta bir aşçıya tarifini yazdırmak zor ("biraz tuz, kıvamını görünce..."), ama ona 1000 yemek tattırıp "güzel / değil" dedirtmek kolay. ML, o 1000 cevaptan tarifi geri çıkarır.
- Bu da kolay değil: güncellemesi zor, iyi **generalize** eden model bulmak zor, hâlâ çok emek ister.
- **Content description problemi:** resmi ya da bir sayfa text'i nasıl sayısal temsile, yani bir **feature vector** $\mathbf{v} \in \mathbb{R}^n$'e çeviririz? (Sonra bir classifier "bu bir ELMA" der.)
  - Klasik cevap: **elle**; örnekleri inceleyip **featurizer / descriptor** tasarlayarak (hand-crafted features).

#### AI trendleri

- Bilimsel makale başlıklarındaki kelime frekanslarına göre (1980'ler → 2020'ler): **learning** her dönemde AI'ın ilgi odağında kaldı.

#### Neocognitron — Fukushima (1980)

- Hubel & Wiesel'den esinlenen hiyerarşik, çok katmanlı bir neural network. Japon el yazısı karakter tanıma ve başka pattern recognition task'lerinde kullanıldı; CNN'lerin ilham kaynağı.
- Birbirini izleyen **simple cell** (≈ convolution) ve **complex cell** (≈ pooling) katmanları.
- Backpropagation gibi gradient tabanlı (supervised) bir training algoritması yoktu; ağırlıklar unsupervised, self-organizing bir kuralla ayarlanıyordu.
- Yapısı bugünkü CNN'lere çok benziyor.

#### MLP ve backpropagation (1980'ler–90'lar)

- Neural network'lerin dönüşü: **Multilayer Perceptron (MLP)**, bir feed-forward network. Her nöron bir perceptron; her nöronun output'u bir sonrakinin input'u:

$$
o_j = \sigma(\text{net}_j) = \sigma\Big(\sum_{k=1}^{n} w_{kj}\, o_k\Big)
$$

- $o_k$: önceki katmandaki $k$. nöronun output'u, $w_{kj}$: $k$'dan $j$'ye ağırlık, $\sigma$: activation fonksiyonu (step yerine türevlenebilir, ör. sigmoid).

![MLP: input layer, iki hidden layer, output layer](../../../DL/fig/l01_p036_1.png)

- **Universal approximation:** tek bir hidden layer'ı (yeterince nöronu) olan MLP bile herhangi bir sürekli fonksiyonu (compact bir küme üzerinde) istenen hassasiyetle yaklaşık temsil edebilir (Cybenko, 1989, sigmoid için).
  - 1993 ve 1999'da bu özelliğin, activation fonksiyonunun **polynomial olmaması** ile eşdeğer olduğu gösterildi (Leshno et al., 1993; Pinkus, 1999).
  - Dikkat: "temsil edebilir" ≠ "öğrenebilir". Teorem gereken nöron sayısını ve bu ağırlıkları bulmayı garanti etmez.
- **Backpropagation** (Rumelhart, Hinton, Williams, 1986): MLP'leri eğitmek için algoritma (Lecture 4).
- **Convolutional neural nets** (LeCun et al., 1989).
- **LSTM** (Hochreiter & Schmidhuber, 1997).
- Classification'da en büyük değeri veren output unit (sınıf) kazanır.

#### Katman sayısının etkisi

| Yapı | Karar sınırı (data space'te) |
|---|---|
| 0 hidden layer (perceptron) | Sadece linear sınır |
| 1 hidden layer | Linear sınırları birleştirebilir (ör. convex bölgeler) |
| 2+ hidden layer | Keyfi karmaşık sınırlar üretebilir |

- Daha çok katman → daha çok representation power (ve öğrenilecek daha çok parametre).
- O zaman neden hemen daha derin network'lere gidilmedi?
  - Ek parametreleri öğrenecek **data** var mı?
  - Backprop derin network'lerde çalışıyor mu (vanishing gradient)?
  - **Computational complexity?**

#### Curse of dimensionality

- Genel bir classifier problemi, NN'e özgü değil. Uzayı düzgün (uniform) kaplamak için gereken training sample sayısı boyut sayısına göre **exponential** artar.
- Örnek: her eksende 4 bölme → 1 boyut 4 nokta, 2 boyut $4^2 = 16$, 3 boyut $4^3 = 64$; genel olarak $4^d$.
- Daha çok boyut → daha iyi betimleme → classifier için daha çok veri gerekir. "Neden daha fazla feature kullanmıyoruz?" sorusunun cevabı bu.
- Bunu şöyle düşün: bir koridorda kayıp anahtarı aramak kolay (1D), bir odada daha zor (2D), bir binada çok daha zor (3D). Her yeni boyut aranacak alanı katlıyor.

#### AI topluluğu hâlâ şüpheci (2. winter dönemi)

- **Vanishing gradient:** network çok katmanlı olamıyor, betimleme kapasitesi sınırlı.
- "Benim feature'larım çalışıyorken neden feature'ları otomatik üreteyim?"
- **Non-convex optimization:** global optimum garantisi yok.
- **Black-box:** sınırlı explainability/interpretability.
- Eğitimi yavaş, çok veri istiyor.
- SVM'ler (1995) ve Random Forest'lar (2001) tarafından gölgede bırakıldı. Neden? Convex (SVM), az veriyle iyi, teorisi temiz, ayarı kolay.
- Yıllar geçti, büyük yıllık yarışmalar düzenlendi; **hand-crafted feature + SVM (ya da RF)** hükmetti. Hata oranları yılda bir puan civarında düşüyordu.

#### Fırtına öncesi sessizlik

- **LeNet-5** (LeCun et al., 1998): CNN'lerin dönüşü. O zaman pek ilgi görmedi.
  - Document recognition için kullanıldı; NCR tarafından el yazısı çek okumada ticari olarak kullanıldı.
  - Hâlâ yavaş eğitiliyordu ve black-box'tı; ama en azından **hand-crafted feature gerektirmiyordu**.
  - Sorunlar: eğitmesi zor ve yavaş, özel (custom) çözüm, çok fazla tweaking.

![LeNet-5 mimarisi (LeCun et al., 1998): conv → subsampling → conv → subsampling → full connection](../../../DL/fig/l01_p041_1.png)

- **Pascal VOC** (2005–2012): ilk büyük ölçekli challenge; 20 sınıf, ~11k görüntü. Classification, segmentation, action classification, insan vücut parçası (baş, el, ayak) sınıflandırma.
- **ImageNet** (2009): herkes algoritmalara odaklanmışken Fei-Fei Li **veri eksikliğine** odaklandı ve ImageNet'i kurmaya başladı (2000'lerin ortası, Princeton'da başladı; sonra Stanford).
  - ~14 milyon elle etiketlenmiş görüntü, ~20.000 kategori; ~1 milyonunda bounding box annotation'ı da var. CVPR 2009'da **poster** olarak sunuldu.
  - Pascal VOC ile birlikte **ILSVRC** (ImageNet Large Scale Visual Recognition Challenge, 1000 sınıf) doğdu.
  - 2011'de "iyi" bir top-5 error rate yaklaşık %25'ti.
- **Top-5 error:** modelin en olası 5 tahmininin hiçbiri doğru sınıf değilse hata sayılır.

#### Ve fırtına başlar: AlexNet (2012)

- Derin bir CNN olan **AlexNet** (Krizhevsky, Sutskever, Hinton) ~%15.3 top-5 error ile girdiği iki task'i de kazandı.

| Takım | Top-5 error (%) |
|---|---|
| SuperVision (Toronto) — AlexNet | 15.3 |
| ISI (Tokyo) | 26.2 |
| VGG (Oxford) | 27.0 |
| XRCE (INRIA) | 27.1 |
| UvA (Amsterdam) | 29.6 |

- İkinciyle arada ~11 puan fark var; o zamana kadar yıllık iyileşme ~1 puandı.

### 1.5 Neden o zaman oldu? 1998 → 2012 arasında ne değişti?

| Etken | Ne oldu? |
|---|---|
| **Better hardware** | CPU'lar hızlandı (1998'de Pentium II ~400 MHz; bugün stok ~6 GHz, overclock rekorları 9 GHz üstü). GPU'lar genel amaçlı hesaplama için kullanılabilir oldu (2005-06; CUDA 2007). |
| **More data** | Ucuz kameralar, smartphone'lar, online görüntü arşivleri. Yapılandırılmış dataset'ler (Pascal, ImageNet). |
| **Better algorithms** | Vanishing gradient'e bir çözüm: layer-wise pretraining (Hinton & Salakhutdinov, 2006); greedy layer-wise training (Bengio et al., 2007); Convolutional Deep Belief Networks (Lee et al., 2009); "Understanding the difficulty of training deep feedforward neural networks" (Glorot & Bengio, 2010). |

- NN araştırması hiç durmadı; sadece o zamana kadar mainstream değildi.
- (Hocanın notu: ilk PC'si 1997'de 166 MHz Cyrix CPU'luydu.)

### 1.6 Hype

- ImageNet'in iki task'ini büyük farkla kazanmak akademi ve endüstriden **çok büyük ilgi** çekti. Deep learning her yere uygulanan son trend oldu.
- Uygulama örnekleri (slaytlardaki görseller):
  - Classification ve retrieval
  - Detection ve segmentation
  - Image/video captioning
  - Style transfer (ne işe yarar? sanatsal filtreler, data augmentation, domain adaptation)
  - Medical image analysis, remote sensing (uydu) image analysis
  - Fotoğraftan ne çıkarılabildiğini gösteren siteler (imagecaptiongenerator.com, theyseeyourphotos.com)
- **Large Language Models:** transformer network'lere dayanır. LLM'lerin Turing testini geçtiğine dair iddialar var, ama hocanın bildiği kadarıyla hiçbiri kanıtlanmadı.
  - Parametre sayıları trilyon mertebesine çıktı (ör. büyük ticari modeller için sıklıkla 1 trilyon üstü tahminler konuşuluyor; çoğu şirket bunu resmi olarak açıklamıyor).

### 1.7 Neden bu kadar popüler?

#### 1) Compositionality

- Non-linear dönüşümlerden oluşan katman hiyerarşisi, giderek daha **soyut** kavramlar öğrenir:
  - Image: pixel → edge → texton → motif → part → object
  - Text: character → word → word group → clause → sentence → story
- Akış: low-level features → mid-level features → high-level features → trainable classifier → output. Soyutlama seviyesi arttıkça artar.
- Daha çok katman → modellenebilen fonksiyonlar daha karmaşık.
- Zeiler & Fergus (2013): ImageNet üzerinde eğitilmiş bir CNN'in feature visualization'ı; ilk katmanlar kenar/renk, orta katmanlar doku/motif, son katmanlar nesne parçaları.

![Zeiler & Fergus (2013): derin katmanlarda öğrenilen feature'ların görselleştirmesi (daire, göz, yazı gibi parçalar)](../../../DL/fig/l01_p061_2.png)

- Bunu şöyle düşün: Lego gibi. En altta tek tek tuğlalar (kenarlar), onlarla duvar ve pencere (motifler), onlarla ev (nesne). Her katman bir öncekinin parçalarını birleştiriyor.

#### 2) End-to-end learning (+ representation learning)

- Ayrı bir **featurization** adımı yok artık!

![Klasik: görüntü → insan feature tasarlar → features → classifier. Deep learning: görüntü → tek bir CNN (feature + classifier birlikte öğrenilir)](../../../DL/fig/l01_p062_1.png)

| | Klasik pipeline | Deep learning |
|---|---|---|
| Feature | Elle tasarlanır (ter ve gözyaşı) | Veriden öğrenilir |
| Gerekenler | Matematik + ML + az veri + düşük donanım | Matematik + ML + **çok veri** + çoğu zaman güçlü donanım |
| Optimize edilen | Sadece classifier | Tüm pipeline birlikte |

- Üstelik sürekli artan veri miktarını sonunda **değerlendirebilen** bir yöntemimiz oldu: klasik yöntemlerin performansı veri arttıkça bir noktada doyuma ulaşır, büyük network'ler ise veriyle ölçeklenmeye devam eder.

### 1.8 Her şey mükemmel mi? Hayır

- Veri **bol ve kaliteli** değilse network'ler tipik olarak **overfit** eder.
- Model distillation'a rağmen çoğu çözüm inference'ta hâlâ GPU ister → deployment maliyeti artar.
- Network tasarımı ve optimizasyonu hâlâ bilimden çok sanat (ya da büyücülük).
- Explainability ve interpretability sınırlı.

### 1.9 Ne tür deep network'ler var?

- Deep convolutional neural networks (Convnets, CNN)
- Stacked (variational, masked) auto-encoders (SAE)
- Deep belief networks (DBN)
- Restricted Boltzmann Machines (RBM)
- Recurrent neural networks (RNN)
- Long short-term memory networks (LSTM)
- Vision transformers (ViT)
- State space models (SSM)
- Computer vision'da amiral gemisi uzun süre convnet'ler oldu; NLP'de ise transformer'lar.
- (Slaytta ayrıca Kris Kitani'den "etkili bir ML/DS CV'si nasıl yazılır" görseli var.)

### 1.10 Yazılım kütüphaneleri

| Kütüphane | Kim / not |
|---|---|
| TensorFlow, TensorFlow.js | Google |
| PyTorch, PyTorch Lightning | Meta AI (Lightning: Lightning AI) |
| ONNX (Open Neural Network Exchange) | Microsoft, Meta ve IBM, Huawei, Intel, AMD vb. destekli model değişim formatı |
| Caffe → Caffe2 | Caffe: UC Berkeley; Caffe2: Facebook, 2018'de PyTorch'a katıldı |
| MXNet | Apache; Amazon'un benimsediği framework |
| Theano | University of Montreal (2007) |
| DL4J | Java |
| Keras | 2015, François Chollet |

- Eskiden Ubuntu 14'e Caffe + NVIDIA driver + CUDA kurmak 42 adımlı, 2 haftalık bir kabustu.
- Bu handbook'taki kodlar PyTorch ile.

#### İlk örnek: end-to-end bir network (PyTorch quickstart)

- Feature'ları elle çıkarmak yok: ham pikseller ($28 \times 28$) doğrudan network'e girer, feature'lar ve classifier birlikte öğrenilir.

```python
# Define model
class NeuralNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.flatten = nn.Flatten()
        self.linear_relu_stack = nn.Sequential(
            nn.Linear(28*28, 512),
            nn.ReLU(),
            nn.Linear(512, 512),
            nn.ReLU(),
            nn.Linear(512, 10)
        )

    def forward(self, x):
        x = self.flatten(x)
        logits = self.linear_relu_stack(x)
        return logits

model = NeuralNetwork().to(device)
print(model)
```

> Kaynak: [Quickstart — PyTorch Tutorials](https://docs.pytorch.org/tutorials/beginner/basics/quickstart_tutorial.html) — pytorch/tutorials, [beginner_source/basics/quickstart_tutorial.py#L93-L112](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/basics/quickstart_tutorial.py#L93-L112)

```python
loss_fn = nn.CrossEntropyLoss()
optimizer = torch.optim.SGD(model.parameters(), lr=1e-3)

def train(dataloader, model, loss_fn, optimizer):
    size = len(dataloader.dataset)
    model.train()
    for batch, (X, y) in enumerate(dataloader):
        X, y = X.to(device), y.to(device)

        # Compute prediction error
        pred = model(X)
        loss = loss_fn(pred, y)

        # Backpropagation
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()

        if batch % 100 == 0:
            loss, current = loss.item(), (batch + 1) * len(X)
            print(f"loss: {loss:>7f}  [{current:>5d}/{size:>5d}]")
```

> Kaynak: [Quickstart — PyTorch Tutorials](https://docs.pytorch.org/tutorials/beginner/basics/quickstart_tutorial.html) — pytorch/tutorials, [beginner_source/basics/quickstart_tutorial.py#L130-L155](https://github.com/pytorch/tutorials/blob/5277794075fd393cf24f139ac978f96bc06b5aa3/beginner_source/basics/quickstart_tutorial.py#L130-L155) (aradaki yorum satırları çıkarıldı)

- Buradaki her parçayı (loss, gradient, SGD, backprop, `nn.Module`) sonraki lecture'larda tek tek açacağız.

### 1.11 State of the art'ı takip etmek

- **Dergiler:** Foundations and Trends in Machine Learning; Nature Machine Intelligence; IEEE TPAMI; IEEE TNNLS; International Journal of Computer Vision; Neural Networks; Pattern Recognition.
- **Konferanslar:** CVPR, ECCV, NeurIPS (eski adıyla NIPS), ICLR, ICCV, AAAI, ICML ve daha fazlası.
- Bu alanda ciddiysen **haftada en az bir paper** okumayı alışkanlık hâline getir.

### Sık yapılan hatalar / sınav tuzakları

- "Perceptron XOR'u çözemez" doğru; "neural network'ler XOR'u çözemez" **yanlış**. Tek bir hidden layer yeter (Lecture 3).
- Universal approximation theorem "her fonksiyonu **temsil edebilir**" der; öğrenilebilirliği, gereken nöron sayısını ya da generalization'ı garanti etmez.
- Minsky & Papert sinir ağlarının imkânsız olduğunu kanıtlamadı; sadece **tek katmanlı** perceptron'un sınırını gösterdi. Sonuçların aşırı genellenmesi ilk winter'ı tetikledi.
- Curse of dimensionality NN'e özgü değil; tüm classifier'ların problemi.
- AlexNet'in başarısını tek bir sebebe bağlama: hardware (GPU) + data (ImageNet) + algorithm (ReLU, dropout, iyi init vb.) birlikte.
- Top-5 error ile top-1 error'u karıştırma.

### Endüstride

- Görüntü, ses ve text gibi **yapılandırılmamış** veride deep learning standart; tablo (tabular) veride gradient boosting (XGBoost, LightGBM) hâlâ çok güçlü bir rakip.
- Araştırmada PyTorch baskın; deployment'ta ONNX, TorchScript/`torch.export`, TensorRT gibi araçlarla model taşınır ve hızlandırılır.
- Az veri varsa sıfırdan eğitmek yerine **pretrained** bir modelden **transfer learning / fine-tuning** yapmak norm.

### Kaynaklar

- LeCun, Y., Bengio, Y., Hinton, G. (2015). Deep learning. *Nature*, 521, 436–444. [nature.com/articles/nature14539](https://www.nature.com/articles/nature14539)
- McCulloch, W. S., Pitts, W. (1943). A logical calculus of the ideas immanent in nervous activity. *Bulletin of Mathematical Biophysics*, 5, 115–133. [doi:10.1007/BF02478259](https://link.springer.com/article/10.1007/BF02478259)
- Rosenblatt, F. (1958). The perceptron: A probabilistic model for information storage and organization in the brain. *Psychological Review*, 65(6), 386–408. [doi:10.1037/h0042519](https://doi.org/10.1037/h0042519)
- Hubel, D. H., Wiesel, T. N. (1959). Receptive fields of single neurones in the cat's striate cortex. *The Journal of Physiology*, 148(3), 574–591. [doi:10.1113/jphysiol.1959.sp006308](https://doi.org/10.1113/jphysiol.1959.sp006308)
- Fukushima, K. (1980). Neocognitron. *Biological Cybernetics*, 36, 193–202. [doi:10.1007/BF00344251](https://link.springer.com/article/10.1007/BF00344251)
- Rumelhart, D. E., Hinton, G. E., Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323, 533–536. [nature.com/articles/323533a0](https://www.nature.com/articles/323533a0)
- Cybenko, G. (1989). Approximation by superpositions of a sigmoidal function. *Mathematics of Control, Signals and Systems*, 2, 303–314. [doi:10.1007/BF02551274](https://link.springer.com/article/10.1007/BF02551274)
- Hochreiter, S., Schmidhuber, J. (1997). Long Short-Term Memory. *Neural Computation*, 9(8), 1735–1780. [doi:10.1162/neco.1997.9.8.1735](https://doi.org/10.1162/neco.1997.9.8.1735)
- LeCun, Y., Bottou, L., Bengio, Y., Haffner, P. (1998). Gradient-based learning applied to document recognition. *Proceedings of the IEEE*, 86(11). [PDF](http://yann.lecun.com/exdb/publis/pdf/lecun-01a.pdf)
- Hinton, G. E., Salakhutdinov, R. R. (2006). Reducing the dimensionality of data with neural networks. *Science*, 313, 504–507. [doi:10.1126/science.1127647](https://doi.org/10.1126/science.1127647)
- Deng, J. et al. (2009). ImageNet: A large-scale hierarchical image database. *CVPR 2009*. [doi:10.1109/CVPR.2009.5206848](https://doi.org/10.1109/CVPR.2009.5206848)
- Glorot, X., Bengio, Y. (2010). Understanding the difficulty of training deep feedforward neural networks. *AISTATS 2010*, PMLR 9. [proceedings.mlr.press/v9/glorot10a.html](https://proceedings.mlr.press/v9/glorot10a.html)
- Krizhevsky, A., Sutskever, I., Hinton, G. E. (2012). ImageNet classification with deep convolutional neural networks. *NeurIPS 2012*. [papers.nips.cc](https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html)
- Zeiler, M. D., Fergus, R. (2013). Visualizing and understanding convolutional networks. [arXiv:1311.2901](https://arxiv.org/abs/1311.2901)
- Zhang, A., Lipton, Z. C., Li, M., Smola, A. J. *Dive into Deep Learning*. [d2l.ai](https://d2l.ai/) — Bölüm 1 (Introduction).
- Goodfellow, I., Bengio, Y., Courville, A. (2016). *Deep Learning*, MIT Press. [deeplearningbook.org](https://www.deeplearningbook.org/) — Bölüm 1.2 (Historical trends).
