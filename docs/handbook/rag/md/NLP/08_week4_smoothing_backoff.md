---
course: NLP
course_title: "Natural Language Processing"
title: "Week 4.2 — Sampling, Smoothing, Interpolation and Backoff"
language: tr
source: NLP/08_week4_smoothing_backoff.md
covers:
  - "Sampling: Shannon'ın kitap yöntemi ve bir dağılımdan örnekleme; character n-gram'lar."
  - "Unseen word / sparse data problemi ve MLE'nin kusuru; smoothing sezgisi (\"denied the\" örneği)."
  - "Add-one (Laplace) ve add-k smoothing, reconstituted counts, sınırları (\"Turkish tea drinkers\" örneği)."
  - "Interpolation (λ seçimi dev set üzerinde), backoff, Katz backoff ve Stupid Backoff."
  - "Kneser-Ney sezgisi (\"York\" örneği) ve word similarity: class-based ve distributed (embedding) LM'ler."
sections:
  - {line: 46, title: "Some questions from the previous lecture"}
  - {line: 52, title: "Sampling"}
  - {line: 96, title: "Could we have n-grams for characters instead of words?"}
  - {line: 108, title: "What happens with an unseen word in the test data?"}
  - {line: 118, title: "Sparse Data"}
  - {line: 139, title: "Smoothing intuition"}
  - {line: 160, title: "Add-one (Laplace) Smoothing"}
  - {line: 246, title: "Interpolation and Backoff"}
  - {line: 358, title: "Another example — \"York\""}
  - {line: 366, title: "Kneser-Ney Smoothing — only the idea"}
  - {line: 395, title: "Smoothing — could we do better?"}
  - {line: 404, title: "Word Similarity"}
  - {line: 424, title: "Summary"}
  - {line: 432, title: "Learning goals (Week 4) — revisited"}
  - {line: 440, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 450, title: "Endüstride"}
  - {line: 457, title: "Pratik"}
  - {line: 466, title: "Kaynaklar"}
---

## Week 4.2 — Sampling, Smoothing, Interpolation and Backoff

**Bu bölümde:**

- Sampling: Shannon'ın kitap yöntemi ve bir dağılımdan örnekleme; character n-gram'lar.
- Unseen word / sparse data problemi ve MLE'nin kusuru; smoothing sezgisi ("denied the" örneği).
- Add-one (Laplace) ve add-k smoothing, reconstituted counts, sınırları ("Turkish tea drinkers" örneği).
- Interpolation (λ seçimi dev set üzerinde), backoff, Katz backoff ve Stupid Backoff.
- Kneser-Ney sezgisi ("York" örneği) ve word similarity: class-based ve distributed (embedding) LM'ler.

> Ana kaynak: SLP3 Chapter 3 (3.4 Sampling, 3.6 Smoothing, 3.7 Interpolation/Backoff; Kneser-Ney ekte). Week 4 slaytları "Language Models — Smoothing" (Week 4.2).

### Some questions from the previous lecture

- **What happens when we sample from a dataset with dominating word frequencies?**
    - Sayıya dayalı olasılıklar "the", "a", "an" gibi kelimeler tarafından domine edilir; üretilen metin de en yaygın kelimelerin bir kombinasyonu olabilir.
- **How do we sample?** → aşağıda.

### Sampling

#### Shannon's sampling

Claude Shannon (information theory'nin öncülerinden) bir kitaptan dil örneklemeyi şöyle tarif etti:

- Kitabı rastgele bir sayfada aç ve rastgele bir **harf** seç; bu harfi kaydet. (Bu, bir dağılımdan örneklemeyi simüle ediyor.)
- Başka bir sayfaya geç ve bu harfle karşılaşana kadar oku. Ondan **sonra gelen** harfi kaydet.
- Başka bir sayfada bu ikinci harfi ara, ondan sonra geleni kaydet, vb.

Sonuç: harflerin birbirini ne sıklıkla takip ettiğine dayalı rastgele metin — aslında elle yapılmış bir **bigram (character) sampling**.

#### Sampling from a distribution

- Select a **random value between 0 and 1**.
- Kelimelerin olasılıklarını 0–1 aralığına art arda diz (cumulative). Rastgele sayının düştüğü aralığa karşılık gelen kelimeyi seç.
    - Örn. "the" = 0.06, "of" = 0.03, … ise "the" $[0, 0.06)$ aralığını, "of" $[0.06, 0.09)$ aralığını kaplar. Rastgele sayı 0.05 gelirse "the" seçilir.
- Bunu sentence-end token `</s>` üretilene kadar tekrarla (noktalama da kelime gibi üretilir).
- Üretilen metin en yaygın kelimelerin kombinasyonu olabilir.

![Unigram sampling'in görselleştirmesi: kelimelerin olasılıkları 0–1 doğrusu üzerinde art arda diziliyor; sık kelimeler (the, of, a) geniş, nadir kelimeler (however, polyphonic) çok dar aralık kaplıyor](../../../NLP/fig/nlpA_book_slp3_fig3_3.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 3.3 — [Chapter 3 "N-gram Language Models" PDF](https://web.stanford.edu/~jurafsky/slp3/3.pdf)

Yukarıdaki cumulative fikrin resmi: "the" $[0, 0.06)$, "of" $[0.06, 0.09)$ aralığını kaplıyor. 0–1 arasında rastgele bir sayı çekip düştüğü aralıktaki kelimeyi seçince sık kelimeler sık, *polyphonic* gibi nadir kelimeler ($p = 0.0000018$) neredeyse hiç seçilmiyor.

```python
import random

def sample_next(dist):
    """dist: {kelime: olasılık}, olasılıkların toplamı 1."""
    r = random.random()          # 0 ile 1 arasında rastgele sayı
    cumulative = 0.0
    for word, p in dist.items():
        cumulative += p
        if r < cumulative:       # r bu kelimenin aralığına düştü
            return word
    return word                  # float yuvarlama hatasına karşı

print(sample_next({"the": 0.06, "of": 0.03, "and": 0.91}))
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### Could we have n-grams for characters instead of words?

Evet — göreve ve storage space'e bağlı.

| | Character n-gram | Word n-gram |
|---|---|---|
| Storage | Çok daha az yer (İngilizcede 26 harf + noktalama vs. on binlerce kelime) | Büyük vocabulary → büyük tablo |
| Context | Daha az bağlam: tek tek karakterler az anlam taşır | Daha fazla anlam/bağlam |
| İyi olduğu işler | Stylistic analysis (stil analizi), yazarın **native language**'ını bulmak, **authorship recognition** (yazarlık tanıma), dil tespiti | Kelime düzeyi semantik gerektiren işler |

- Yazım stili, karakterlerin ve küçük birimlerin nasıl bir araya geldiğinden yakalanabilir; bazı yazarların karakteristik karakter örüntüleri var. Classification'a sonraki hafta geçiyoruz.

### What happens with an unseen word in the test data?

Eğitimde hiç görülmemiş bir kelime/N-gram için olasılık hesaplarsak:

- **Zero probability:** Model 0 verir; dizideki tek bir 0, bütün dizinin olasılığını 0 yapar.
- **Logarithmic issues:** $\log 0$ tanımsız → log probability hesaplanamaz.
- **Perplexity problems:** Perplexity $P^{-1/N}$ olduğu için 0 olasılık **sıfıra bölme** demek → perplexity hesaplanamaz.

Ne yapabiliriz? → smoothing.

### Sparse Data

- Sparsity is an issue once again! **Sparse data:** olası N-gram'ların çoğu eğitimde ya çok nadir görülür ya hiç görülmez. Büyük vocabulary'lerde özellikle ciddi.
- **N-grams not seen before:** Model, görmediği bigram/trigram'lara 0 olasılık verir.
- **Even unigrams:** Problem unigram'larda bile var — kelime frekans tablosunun **long tail**'inde çok nadir görülen kelimeler; bunlar test'te çıkınca sorun olur.

#### The flaw of MLE

- MLE, olasılıkları **training data'yı maksimum olası kılacak** şekilde tahmin eder.
    - Sık görülen N-gram'lara yüksek olasılık → training data'ya **overfit**.
    - Geri kalan her şey (unseen data) **minimally probable**, yani 0.
- Sonuç: yeni ya da nadir verilere genelleme yapamaz, yanlış tahminler ve cümle üretimi.

#### Solution: Smoothing

**Smoothing** (yumuşatma; diğer adıyla **discounting**), görülmüş veriden olasılık kütlesi "çalıp" görülmemiş veriye aktarır:

- **Adjust probabilities:** görülmemiş N-gram'lar 0 yerine küçük bir olasılık alır.
- **Balance:** sık kelimeler aşırı domine etmez, nadir/görülmemiş kelimeler de şans bulur.
- Farklı varsayımlara dayanan pek çok yöntem var; ilki Add-one (Laplace).

### Smoothing intuition

Sparse statistics varken, daha iyi genelleme için probability mass "çalarız" (Dan Klein'ın örneği):

| | Smoothing öncesi: $P(w \mid \text{denied the})$ | Smoothing sonrası |
|---|---|---|
| allegations | 3 | 2.5 |
| reports | 2 | 1.5 |
| claims | 1 | 0.5 |
| request | 1 | 0.5 |
| other (attack, man, outcome, …) | 0 | 2 |
| **total** | **7** | **7** |

![Smoothing öncesi: "denied the"dan sonra sadece görülen 4 kelime olasılık alıyor](../../../NLP/fig/nlpA_smoothing_before.png)

![Smoothing sonrası: görülen kelimelerden kesilen kütle görülmemiş kelimelere (attack, man, outcome, …) dağıtılıyor](../../../NLP/fig/nlpA_smoothing_after.png)

- Önce: allegations $3/7$, reports $2/7$, claims $1/7$, request $1/7$; "attack", "man" gibi görülmemiş kelimeler 0.
- Sonra: allegations $2.5/7$, reports $1.5/7$, claims ve request $0.5/7$; **$2/7$ görülmemiş kelimelere** kalıyor.
- Amaç: sıfır olasılıkları önlemek, genellemeyi iyileştirmek.

### Add-one (Laplace) Smoothing

**Fikir:** Her kelimeyi (her N-gram'ı) en az bir kez görmüş gibi davran — tüm sayımlara 1 ekle.

MLE (bigram):

$$
P_{\text{MLE}}(w_n \mid w_{n-1}) = \frac{C(w_{n-1} w_n)}{C(w_{n-1})}
$$

Add-1 estimate:

$$
P_{\text{Laplace}}(w_n \mid w_{n-1}) = \frac{C(w_{n-1} w_n) + 1}{\sum_{w}\left(C(w_{n-1} w) + 1\right)} = \frac{C(w_{n-1} w_n) + 1}{C(w_{n-1}) + V}
$$

- $V$: vocabulary'deki kelime sayısı. Paydaya $V$ eklenir çünkü bağlamdan sonra gelebilecek **her** $V$ kelimenin sayısına 1 ekledik; olasılıkların toplamı hâlâ 1 olmalı.
- Unigram için: $P_{\text{Laplace}}(w_i) = \frac{c_i + 1}{N + V}$.
- **Effect:** probability mass sık kelimelerden görülmemiş kelimelere aktarılır.

#### Example

Corpus'umuzda $V = 10000$; $C(\text{yesterday looked savory}) = 0$; $C(\text{yesterday looked delicious}) = 1$ ve "yesterday looked delicious", "yesterday looked" ile başlayan **tek** trigram (yani $C(\text{yesterday looked}) = 1$).

| | MLE estimate | Add-1 estimate |
|---|---|---|
| $P(\text{savory} \mid \text{yesterday looked})$ | $0$ | $\frac{0+1}{1+10000} = \frac{1}{10001}$ |
| $P(\text{delicious} \mid \text{yesterday looked})$ | $1$ | $\frac{1+1}{1+10000} = \frac{2}{10001}$ |

"delicious"un olasılığı 1'den yaklaşık 0.0002'ye düştü — add-1 çok fazla kütle çalıyor.

#### Berkeley Restaurant corpus — Laplace

Laplace-smoothed bigram olasılıkları $P^{*}(w_n \mid w_{n-1}) = \frac{C(w_{n-1}w_n)+1}{C(w_{n-1})+V}$ ile hesaplanır. Smoothing'in sayıları ne kadar değiştirdiğini görmek için **reconstituted (adjusted) counts**'a geri dönebiliriz:

$$
c^{*}(w_{n-1} w_n) = \frac{\left[C(w_{n-1} w_n) + 1\right] \times C(w_{n-1})}{C(w_{n-1}) + V}
$$

![Comparison: üstte orijinal bigram sayıları, altta add-1 sonrası reconstituted sayılar](../../../NLP/fig/nlpA_laplace_comparison.png)

- "i want" 827 → 527; "want to" 608 → 238; "chinese food" 82 → 8.2 (on kat azalma!).
- Sıfırlar 0.098–0.64 gibi değerlere çıkıyor. Yani add-1 sık bigram'lardan çok büyük kütle alıyor.

#### Another example — more common context

$V = 10000$; bu sefer bağlam daha yaygın: $C(w_1, w_2) = 100$, $C(w_1, w_2, w_3) = 10$.

| | MLE estimate | Add-1 estimate |
|---|---|---|
| $P(w_3 \mid w_1, w_2)$ | $\frac{10}{100} = 0.1$ | $\frac{10+1}{100+10000} \approx 0.0011$ |

Sık bağlamda bile olasılık ~100 kat düşüyor.

#### Limitations of Add-1

- **Add-1 takes too much away!** Her olası çifte 1 eklemek sık kelimelerin olasılığını olması gerekenden çok düşürür, modeli bozar.
- **Add-k:** 1 yerine daha küçük bir $k$ (ör. 0.5, 0.05, 0.01) ekle; $k$ dev set üzerinde optimize edilir:

$$
P_{\text{Add-}k}(w_n \mid w_{n-1}) = \frac{C(w_{n-1} w_n) + k}{C(w_{n-1}) + kV}
$$

- **Still a blunt tool** when the vocabulary size is large: büyük vocabulary'de nadir/görülmemiş kelimelere çok fazla kütle gider.
- **Best uses:** Text classification ve sıfırların çok yaygın olmadığı domain'ler → add-1 / add-k iyi (Naive Bayes'te kullanacağız).
- **Poor for others:** Büyük vocabulary'li ve unseen'in sık olduğu language modeling işlerinde iyi değil; Kneser-Ney gibi gelişmiş yöntemler daha uygun. (Good-Turing de klasik bir alternatif.)

#### Another one! — "Turkish tea"

Training corpus'ta "Turkish tea" var, ama şu trigram'lar yok:

- *Turkish tea drinkers*
- *Turkish tea eaters*

Add-1 veya add-k ile smooth edilmiş bir trigram modeli için hangisi doğru?

- $P(\text{Turkish tea drinkers}) > P(\text{Turkish tea eaters})$
- $P(\text{Turkish tea eaters}) > P(\text{Turkish tea drinkers})$
- $P(\text{Turkish tea drinkers}) = P(\text{Turkish tea eaters})$ ← **doğru cevap**

**Unseen data problem:**

- İkisi de "Turkish tea"dan sonra görülmemiş kelime → add-1/add-k ikisine de aynı küçük olasılığı verir (kelimenin kendisinden bağımsız). Saçma yani.
- Biz "Turkish tea drinkers"ın daha olası olmasını bekleriz. **Smoothing bu problemi çözmüyor.**
- Bunun yerine **interpolation** veya **backoff** kullanırız: trigram'ın tamamı yerine "tea drinkers" vs. "tea eaters" bigram'larının olasılığına bakabiliriz.

### Interpolation and Backoff

Higher-order N-gram için occurrence düşükse **daha az bağlam** kullan. Trigram modeli düşünelim:

| | Interpolation | Backoff |
|---|---|---|
| Fikir | Trigram, bigram ve unigram olasılıklarının **karışımını** kullan | Yeterli kanıt varsa trigram; yoksa bigram; o da yoksa unigram |
| Karar | Hepsi her zaman ağırlıklı katkı yapar | Kademeli, tek bir seviye seçilir (discrete) |

#### Interpolation

Use higher and lower order n-gram models together:

- **High-order n-grams:** daha çok bağlam, ama sparse counts.
- **Low-order n-grams:** daha az bağlam, ama robust counts.

**Linear interpolation:**

$$
P_{\text{INT}}(\text{drinkers} \mid \text{Turkish tea}) = \lambda_1 P(\text{drinkers} \mid \text{Turkish tea}) + \lambda_2 P(\text{drinkers} \mid \text{tea}) + \lambda_3 P(\text{drinkers})
$$

Genel:

$$
\hat{P}(w_n \mid w_{n-2} w_{n-1}) = \lambda_1 P(w_n \mid w_{n-2} w_{n-1}) + \lambda_2 P(w_n \mid w_{n-1}) + \lambda_3 P(w_n), \qquad \sum_i \lambda_i = 1
$$

- $\lambda$'lar toplamı 1 olmalı ki sonuç geçerli bir olasılık olsun.
- Trigram olasılığı düşük güvenilirlikteyse (az occurrence), bigram ve unigram daha genel bağlam katarak daha "yumuşak" bir tahmin verir.

#### How to decide the $\lambda_i$?

$\lambda$'lar, **development set** (held-out set) üzerinde perplexity **en düşük** olacak şekilde seçilir:

1. **Fix the n-gram probabilities on the training data** — trigram, bigram, unigram olasılıkları training corpus'tan hesaplanıp sabitlenir.
2. **Solve for $\lambda$** — dev set üzerinde farklı $\lambda$ kombinasyonları denenir (ya da EM algoritmasıyla bulunur); dev set olasılığını en büyük (perplexity'yi en küçük) yapan set seçilir.

- Trigram verisi güvenilirse trigram ağırlığı yüksek çıkar; bigram/unigram daha güvenilirse onların ağırlığı.
- **Why minimize perplexity?** Perplexity modelin belirsizliğidir; düşük perplexity = sonraki kelimeyi daha iyi tahmin eden model. Held-out üzerinde minimize etmek iyi genelleme sağlar.
- (SLP3: $\lambda$'lar bağlama göre de koşullanabilir — conditional interpolation.)

#### Backoff

- Backoff, interpolation'dan daha **discrete** ve basit.
- $P(\text{drinkers} \mid \text{Turkish tea}) = 0$ ise bigram $P(\text{drinkers} \mid \text{tea})$'ya geç.
- O da 0 ise unigram $P(\text{drinkers})$'a geç.
- Olasılıkları birleştirmez; mevcut olan en yüksek seviyeyi seçer.

**Problem:** Sıfır olan yerlere alt seviyeden olasılık eklersek, toplam olasılık **1'i aşar** — geçerli bir dağılım değil.

- **Çözüm:** Higher-order N-gram'ları **discount** et, kalan kütleyi alt seviyelere dağıt.
- **Katz backoff:** Görülen N-gram'lar için discounted olasılık $P^{*}$ kullanılır; görülmemişler için bir $\alpha$ normalizasyon katsayısıyla alt seviyeye geri çekilir, böylece toplam 1 kalır:

$$
P_{\text{BO}}(w_n \mid w_{n-N+1:n-1}) =
\begin{cases}
P^{*}(w_n \mid w_{n-N+1:n-1}) & \text{if } C(w_{n-N+1:n}) > 0 \\
\alpha(w_{n-N+1:n-1})\, P_{\text{BO}}(w_n \mid w_{n-N+2:n-1}) & \text{otherwise}
\end{cases}
$$

- Discount'u doğru tahmin etmek kolay değil (Katz, Good-Turing discounting kullanır).

#### Stupid Backoff

Pratikte iyi çalışan daha basit bir backoff algoritması (Brants et al., 2007 — Google'ın web ölçekli MT çalışması):

- **Backoff without discounting** → sonuç gerçek bir olasılık **değil** (toplamı 1 değil), o yüzden $P$ yerine **score** $S$ yazılır.
- Basit ve verimli; büyük ölçekli machine translation / text prediction'da çok iyi çalışır.

$$
S(w_i \mid w_{i-k+1}^{i-1}) =
\begin{cases}
\dfrac{\text{count}(w_{i-k+1}^{i})}{\text{count}(w_{i-k+1}^{i-1})} & \text{if } \text{count}(w_{i-k+1}^{i}) > 0 \\[2ex]
0.4 \cdot S(w_i \mid w_{i-k+2}^{i-1}) & \text{otherwise}
\end{cases}
$$

$$
S(w_i) = \frac{\text{count}(w_i)}{N}
$$

Formüllerin açıklaması:

1. **Yüksek sıradaki N-gram için skor:** N-gram'ın sayısı 0'dan büyükse, skor = N-gram sayısı / bağlamın (önceki N-1 kelimenin) sayısı. Örneğin trigram için "New York City" sayısı "New York" sayısına bölünür. Bu standart MLE N-gram olasılığı.
2. **Daha düşük sıradaki N-gram'a geri çekilme:** N-gram'ın sayısı 0 ise model bir alt seviyeye (trigram → bigram) geçer ve yeni bir olasılık hesaplamak yerine alt seviyenin skorunu **0.4** ile çarpar. 0.4, alt seviye N-gram'ın önemini küçültür: trigram yoksa bigram daha düşük ağırlıkla değerlendirilir. (0.4, Brants et al.'ın deneysel olarak iyi bulduğu değer.)
3. **Unigram skoru:** kelimenin sayısı / corpus'taki toplam token sayısı $N$ — kelimenin genel görünme sıklığı.

NLTK'de bu modellerin hazır sınıfları var (`Laplace`, `Lidstone`, `StupidBackoff`, `KneserNeyInterpolated`, `WittenBellInterpolated`, …). `MLE` ile aynı arayüzle kullanılır:

```python
from nltk.lm import Laplace, StupidBackoff, KneserNeyInterpolated
from nltk.lm.preprocessing import padded_everygram_pipeline

text = [['a', 'b', 'c'], ['a', 'c', 'd', 'c', 'e', 'f']]

for model_cls in (Laplace, KneserNeyInterpolated):
    train, vocab = padded_everygram_pipeline(2, text)
    lm = model_cls(2)
    lm.fit(train, vocab)
    # MLE'de 0 olan görülmemiş bigram artık 0 değil
    print(model_cls.__name__, lm.score("d", ["a"]))

train, vocab = padded_everygram_pipeline(2, text)
sb = StupidBackoff(alpha=0.4, order=2)
sb.fit(train, vocab)
print("StupidBackoff", sb.score("d", ["a"]))  # 0.4 * S(d)
```

> Kaynak: [NLTK :: nltk.lm package](https://www.nltk.org/api/nltk.lm.html) — sınıf adları ve `fit`/`score` arayüzü NLTK dokümantasyonundan; örnek oradaki MLE doctest'inden uyarlanmıştır.

### Another example — "York"

- **"York"** kelimesi Europarl corpus'unda sık geçen bir kelime (477 kez) — "foods", "indicates", "providers" ile benzer sıklıkta.
- Ama neredeyse her zaman **"New"**dan sonra geliyor (473 kez).
- Görülmemiş bir bigram bağlamında "York"un olasılığı **düşük** olmalı (yeni bir kelimeden sonra "York" gelmesi pek beklenmez).
- Interpolation/backoff ise unigram'a düşünce "York"a **beklenenden yüksek** olasılık verir — çünkü unigram sayısı yüksek!
- Ders: **Diversity of usage** (kullanım çeşitliliği) önemli.

### Kneser-Ney Smoothing — only the idea

- **Diversity of histories'i hesaba katar.**
- Intuition:
    - Bir kelimenin ham sayısı yerine, o kelimenin **kaç farklı bağlamda (history)** geçtiğini say.
    - "York" kaç **farklı bigram'da ikinci kelime** olarak geçiyor? (Sadece "New York" ve birkaç tane daha → düşük.)
    - Bunu "York" unigram'ının sayısı olarak al.
    - Normalize etmek için **tüm kelimelerin distinct history sayılarının toplamına** böl.
- Sonuç: Çok farklı bağlamlarda görülen kelimeler (ör. "tea" birçok farklı kelimeden sonra gelebilir) yüksek, sınırlı bağlamda görülenler ("York") düşük **continuation probability** alır.

$$
P_{\text{CONTINUATION}}(w) = \frac{\left|\{v : C(v\, w) > 0\}\right|}{\left|\{(u', w') : C(u'\, w') > 0\}\right|}
$$

- Pay: $w$'den önce gelen farklı kelime sayısı. Payda: corpus'taki farklı bigram type sayısı.
- Gerçek denklem daha karmaşık (absolute discounting + interpolation; **modified Kneser-Ney** üç farklı discount kullanır — Chen & Goodman 1998), ama **n-gram'lar için en iyi smoothing yöntemlerinden biri**. KenLM'in `lmplz`'i varsayılan olarak modified Kneser-Ney kullanır.

![Church & Gale (1991): AP newswire'da training set'te 0–9 kez görülen bigram'ların held-out set'teki ortalama sayıları](../../../NLP/fig/nlpA_book_slp3_figC_1.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure C.1 — [Appendix C "Kneser-Ney Smoothing" PDF](https://web.stanford.edu/~jurafsky/slp3/C.pdf)

"Absolute discounting" kısmının sezgisi bu tablodan geliyor: training'de 2–9 kez görülen bir bigram held-out'ta hep yaklaşık **0.75 daha az** görülüyor (2 → 1.25, 3 → 2.24, ...). Kneser-Ney bu yüzden her sayımdan sabit bir $d \approx 0.75$ çıkarıp kalan kütleyi continuation probability ile dağıtıyor.

![Chen & Goodman (1998): farklı smoothing yöntemlerinin baseline'a göre test cross-entropy farkı (düşük = daha iyi), Broadcast News ve Switchboard, trigram](../../../NLP/fig/nlpA_paper_chen1998_fig7.png)

> Figür: Chen & Goodman (1998), *An Empirical Study of Smoothing Techniques for Language Modeling*, Harvard TR-10-98, Figure 7 — [PDF](https://people.eecs.berkeley.edu/~klein/cs294-5/chen_goodman.pdf)

Bu karşılaştırma "n-gram'lar için en iyi smoothing" iddiasının dayanağı: her training set boyutunda ve iki corpus'ta da en alttaki eğri **kneser-ney-mod** (modified Kneser-Ney). Jelinek-Mercer (interpolation) ve Katz (backoff) ortada kalıyor.

### Smoothing — could we do better?

| Yaklaşım | Neye dayanıyor |
|---|---|
| Add-1, add-k | Uniform olasılıklar (her unseen eşit) |
| Interpolation, backoff | Lower-order n-gram olasılıkları |
| Kneser-Ney | Yeni bağlamlarda görünme olasılığı (diversity of history) |
| ? | Başka neyi hesaba katabiliriz? → **word similarity** |

### Word Similarity

İki kelime düşün: $C(w_1) \gg C(w_2)$ — **seagull** (martı, sık) ve **puffin** (deniz papağanı, nadir).

- $P(\text{seagulls} \mid \text{fish caught by})$'ı biliyorsak, bu $P(\text{puffins} \mid \text{fish caught by})$'a yardım eder mi?
- **N-grams: No!** N-gram modeli için "seagulls" ve "puffins" sadece farklı string'ler.
- Ama biz ikisinin de balık yakalayan deniz kuşları olduğunu biliyoruz.

**Early solutions: class-based language models**

- Kelimeleri sınıflara grupla (ör. seagulls ve puffins → "sea birds" sınıfı).
- Olasılığı sınıfa göre hesapla: "Given 'fish caught by', the probability of any sea bird is high."
- Nadir kelimeleri daha iyi ele alır, çünkü model belirli dizilerden değil sınıftan genelleme yapar (ör. Brown clustering).

**Recent solutions: distributed language models**

- Kelimeleri **continuous space**'e projekte et; benzer bağlamlarda geçen kelimeler bu uzayda birbirine yakın olur — **word embeddings** (Word2Vec vb.).
- Seagulls ve puffins benzer bağlamlarda ("fish caught by") geçtiği için benzer vektörlere sahip olur → $P(\text{seagulls} \mid \ldots)$ bilgisi $P(\text{puffins} \mid \ldots)$'a aktarılır, puffins o bağlamda hiç görülmemiş olsa bile.
- Word2Vec ve BERT gibi modellerin temel gücü bu: word similarity ve ortak bağlamlar üzerinden genelleme. (Ayrıntılar Week 6 — vector semantics ve Word2Vec bölümünde.)

### Summary

- N-gram modellerde olasılığı 0 yapan pek çok görülmemiş kelime dizisi olabilir.
- **Smoothing:** görülmemiş n-gram'lara biraz olasılık ver.
    - **Interpolation/Backoff:** higher-order n-gram bilgilendirici değilse daha az bağlam kullan.
    - **Kneser-Ney:** diversity of history — bir n-gram'ın yeni bağlamlarda gelme olasılığı.
    - **Distributed representations:** benzer bağlamlardaki kelimeler hesaplamaya dahil edilir.

### Learning goals (Week 4) — revisited

1. Describe language models.
2. Calculate word-level, sentence-level prediction probabilities.
3. Define N-gram models.
4. Evaluate N-gram models.
5. Apply smoothing, interpolation, and backoff to n-gram probability estimation.

### Sık yapılan hatalar / sınav tuzakları

- Add-1 paydasına **$V$** eklenir (vocabulary size, type sayısı), token sayısı $N$ değil; bigram'da $C(w_{n-1}) + V$.
- Add-1/add-k görülmemiş tüm devamlara **aynı** olasılığı verir → "Turkish tea drinkers = Turkish tea eaters". Bunu çözen interpolation/backoff'tur.
- Interpolation'da $\lambda$'lar **toplamı 1** olmalı ve **dev set** üzerinde ayarlanır, test set üzerinde değil; n-gram olasılıkları ise training set'ten.
- Basit backoff (discount'suz) geçerli bir olasılık dağılımı değildir; Katz discount + $\alpha$ ile düzeltir. Stupid Backoff bilerek düzeltmez → çıktısı **score**, perplexity için uygun değil.
- Stupid Backoff katsayısı **0.4** ve her geri çekilmede tekrar çarpılır (trigram → unigram: $0.4 \times 0.4$).
- Kneser-Ney'in fikri: unigram için ham frekans değil, **kaç farklı kelimeden sonra geldiği** ("York" örneği).
- NB'deki Laplace smoothing ile n-gram smoothing'i karıştırma (sonraki bölüm).

### Endüstride

- **KenLM** (`lmplz`): modified Kneser-Ney ile milyarlarca kelimelik corpus'tan n-gram LM eğitir; ASR decoder'larında (shallow fusion) ve web verisi kalite filtrelemede kullanılır.
- **Stupid Backoff**: Google'ın büyük ölçekli MT sistemlerinde (Brants et al., 2007) trilyon token'lık veride kullanıldı — "basit + çok veri" yaklaşımının klasik örneği.
- **Character n-gram'lar**: fastText'in dil tanıma modeli (`lid.176`) ve subword embedding'leri, authorship attribution araçları.
- Neural LM'lerde smoothing'in yerini **subword tokenization** (BPE — Week 2) ve embedding'ler aldı: OOV problemi tokenization ile, genelleme problemi dağıtık temsillerle çözülüyor.

### Pratik

1. "Turkish tea drinkers" vs. "Turkish tea eaters" — add-1 smoothed trigram modelinde hangisi daha olası?
    - **Cevap:** Eşit; ikisi de görülmemiş, add-1 görülmemişlere aynı olasılığı verir.
2. $V = 10000$, $C(w_1 w_2) = 100$, $C(w_1 w_2 w_3) = 10$. MLE ve add-1 ile $P(w_3 \mid w_1 w_2)$?
    - **Cevap:** MLE $= 0.1$; add-1 $= 11/10100 \approx 0.0011$.
3. Stupid Backoff ile $S(\text{drinkers} \mid \text{Turkish tea})$, trigram ve bigram sayısı 0, $C(\text{drinkers}) = 20$, $N = 10^6$ ise?
    - **Cevap:** $0.4 \times 0.4 \times 20/10^6 = 3.2 \times 10^{-6}$.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 3 (smoothing, interpolation, backoff, Kneser-Ney). <https://web.stanford.edu/~jurafsky/slp3/>
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Appendix C "Kneser-Ney Smoothing". <https://web.stanford.edu/~jurafsky/slp3/C.pdf>
- Katz, S. M. (1987). Estimation of probabilities from sparse data for the language model component of a speech recognizer. *IEEE Transactions on ASSP* 35(3), 400–401. <https://doi.org/10.1109/TASSP.1987.1165125>
- Kneser, R. & Ney, H. (1995). Improved backing-off for M-gram language modeling. *ICASSP 1995*. <https://doi.org/10.1109/ICASSP.1995.479394>
- Chen, S. F. & Goodman, J. (1998). An Empirical Study of Smoothing Techniques for Language Modeling. Harvard TR-10-98. <https://dash.harvard.edu/handle/1/25104739>
- Brants, T., Popat, A. C., Xu, P., Och, F. J. & Dean, J. (2007). Large Language Models in Machine Translation. *EMNLP-CoNLL 2007*. <https://aclanthology.org/D07-1090/>
- Brown, P. F. et al. (1992). Class-Based n-gram Models of Natural Language. *Computational Linguistics* 18(4). <https://aclanthology.org/J92-4003/>
- NLTK `nltk.lm`: <https://www.nltk.org/api/nltk.lm.html>
