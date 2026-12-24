---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 2 — Transformer'a Giriş ve BERT (Encoder)"
language: tr
source: LLM/02_bert_encoder.md
covers:
  - "Transformer mimarisi: Encoder ve Decoder; LLM tanımı"
  - "BERT (encoder, autoencoding) ile GPT (decoder, autoregressive) farkı"
  - "BERT-Base / BERT-Large boyutları, WordPiece tokenization, `[CLS]` / `[SEP]` / `[MASK]`"
  - "BERT'in embedding layer'ı: Token + Segment + Position toplamı (sayısal örnekle)"
  - "Positional encoding: neden gerekli, sinusoidal formül"
  - "Araya Pratik 2 (cevap anahtarlı)"
sections:
  - {line: 38, title: "2.1 Transformer Architecture"}
  - {line: 51, title: "2.2 BERT vs GPT"}
  - {line: 71, title: "2.3 BERT: Bidirectional Encoder Representations from Transformers"}
  - {line: 86, title: "2.4 WordPiece Tokenization ve özel token'lar"}
  - {line: 110, title: "2.5 BERT'in Embedding Layer'ı"}
  - {line: 218, title: "2.6 Positional Encoding: kelime sırası neden kritik?"}
  - {line: 254, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 263, title: "Endüstride"}
  - {line: 268, title: "Pratik"}
  - {line: 373, title: "Kaynaklar"}
---

## Ünite 2 — Transformer'a Giriş ve BERT (Encoder)

**Bu bölümde:**

- Transformer mimarisi: Encoder ve Decoder; LLM tanımı
- BERT (encoder, autoencoding) ile GPT (decoder, autoregressive) farkı
- BERT-Base / BERT-Large boyutları, WordPiece tokenization, `[CLS]` / `[SEP]` / `[MASK]`
- BERT'in embedding layer'ı: Token + Segment + Position toplamı (sayısal örnekle)
- Positional encoding: neden gerekli, sinusoidal formül
- Araya Pratik 2 (cevap anahtarlı)

### 2.1 Transformer Architecture

- **Transformer Architecture**, "Attention Is All You Need" makalesiyle Vaswani ve arkadaşları tarafından 2017'de tanıtılmıştır.
- Bu mimari, kendisinden önceki **RNN** ve **LSTM** gibi ardışık modellerin yerini alarak **massive parallelization** (devasa paralelleştirme) ve daha verimli bir training süreci mümkün kılmıştır.
- Orijinal Transformer modelinde iki ana bileşen (component) bulunur: **Encoder** ve **Decoder**.
  - **Encoder**, input sequence'ı bir kerede okur ve bağlam açısından zengin **context-rich representations** oluşturur; bu yapı özellikle BERT tarafından kullanılır.
  - **Decoder** ise her adımda bir output token üretir; bu süreçte hem Encoder'ın çıktısına (cross-attention) hem de daha önce üretilmiş olan token'lara (previously generated tokens) odaklanır; bu yapı GPT modellerinin temelidir (GPT'de encoder olmadığı için cross-attention kısmı da yoktur, bkz. Ünite 5).

![Orijinal Transformer: solda Encoder (Multi-Head Attention + Feed Forward), sağda Decoder (Masked Multi-Head Attention + cross-attention + Feed Forward)](../../../LLM/fig/p011_0.png)

- **Large Language Models (LLM)**, Transformer architecture kullanılarak türetilen ve insan dilindeki karmaşıklığı ve nüansları anlamak için tasarlanmış yapay zeka modelleridir.
- Bu modeller **vast amount of text data** ile eğitilerek dilin istatistiksel yapısını ve semantik derinliğini kavrar.

### 2.2 BERT vs GPT

| | BERT (Encoder) | GPT (Decoder) |
|---|---|---|
| Type | Autoencoding | Autoregressive |
| Direction | Bidirectional (sees all tokens) | Left-to-right (sees only past tokens) |
| Pre-training Task | Fill in missing words (MLM) | Predict the next token |
| Best For | Understanding tasks (classification, NER, QA) | Generation tasks (text completion, chat) |

- BERT **Autoencoding** tipindeyken GPT **Autoregressive** bir modeldir.
- BERT **Bidirectional** (tüm token'ları aynı anda görür) bir yöne sahipken, GPT **Left-to-right** (sadece geçmiş token'ları görür) çalışır.
- BERT'in pre-training görevi eksik kelimeleri doldurmak (**MLM**) iken; GPT bir sonraki token'ı tahmin etmeye (predict the next token) odaklanır.
- Bu nedenle BERT; classification, NER (Varlık İsmi Tanıma) ve QA (Soru-Cevap) gibi anlama görevlerinde (**understanding tasks**) güçlüyken; GPT metin tamamlama ve chat gibi üretim görevlerinde (**generation tasks**) güçlüdür.

BERT paper'ı farkı oklarla çizer: BERT'te her katmandaki her Transformer bloğu (Trm) alttaki **tüm** pozisyonlardan girdi alır (bidirectional); OpenAI GPT'de oklar yalnızca soldan sağa gider (her pozisyon sadece kendisi ve solundakileri görür); ELMo ise soldan sağa ve sağdan sola iki ayrı LSTM'i eğitip çıktılarını birleştirir (yüzeysel çift yönlülük).

![Pre-training mimarilerinin farkı: BERT (çift yönlü Transformer), OpenAI GPT (soldan sağa Transformer), ELMo (bağımsız eğitilmiş soldan-sağa ve sağdan-sola LSTM'lerin birleşimi).](../../../LLM/fig/paper_devlin2019_fig3.png)

> Figür: Devlin et al. (2019), *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*, Figure 3 — [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)

### 2.3 BERT: Bidirectional Encoder Representations from Transformers

- BERT (Devlin et al., 2019), Transformer mimarisinin **sadece encoder** tarafını kullanır.
- Buradaki ana sezgi, modelin **bidirectional** olmasıdır; yani her token, sequence içindeki diğer tüm token'lara aynı anda dikkat edebilir (attends to).
- Bu mekanizma, bağlamın (context) her iki yönden de derinlemesine anlaşılmasını sağlar. Örneğin "bank" kelimesinin bir nehir kıyısı mı yoksa finansal bir kurum mu olduğu, kelimenin hem sağındaki hem de solundaki ipuçlarından çıkarılır.

![BERT: "Istanbul is a great city" tokenize + embed edilir, N encoder katmanından geçer; her token için bağlamsal temsil R çıkar](../../../LLM/fig/p012_0.png)

| | BERT-Base | BERT-Large |
|---|---|---|
| Encoder Layers | 12 | 24 |
| Hidden Size | 768 | 1024 |
| Attention Heads | 12 | 16 |
| Parameters | 110M | 340M |

### 2.4 WordPiece Tokenization ve özel token'lar

- **WordPiece Tokenization** yönteminde BERT, metni subword token'lara böler ve bu süreçte iki özel token ekler:
  - **`[CLS]`**: başlangıca eklenir; final representation'ı sınıflandırma görevleri için tüm cümlenin özeti kabul edilir.
  - **`[SEP]`**: cümle çiftlerini birbirinden ayırmak için sona ve araya eklenir.
- Ayrıca pre-training sırasında token'ların **%15**'i maskeleme için seçilir (çoğu `[MASK]` token'ı ile değiştirilir; ayrıntı Ünite 3, MLM); böylece modelin bağlamdan kelime çıkarma yeteneği geliştirilir.
- Sözlük dışı kelimelerin yönetimi (**Handling Out-of-Vocabulary, OOV**) için kelimeler bilinen alt kelimelere bölünür; örneğin "İnanç" ismi modelin sözlüğünde yoksa `["ina", "##nc"]` şeklinde parçalanır. `##` öneki "bu parça bir önceki parçanın devamı" demektir.

```python
from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("google-bert/bert-base-uncased")

enc = tok("My dog is cute", "He likes playing")
print(tok.convert_ids_to_tokens(enc["input_ids"]))
# ['[CLS]', 'my', 'dog', 'is', 'cute', '[SEP]', 'he', 'likes', 'playing', '[SEP]']
print(enc["token_type_ids"])   # segment id'leri: ilk cümle 0, ikinci cümle 1
# [0, 0, 0, 0, 0, 0, 1, 1, 1, 1]
print(tok.tokenize("İnanç"))   # sözlükte yoksa '##' ile başlayan alt parçalara bölünür
print(tok.vocab_size)          # 30522
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (`AutoTokenizer` API'si Hugging Face Transformers'tandır; "İnanç" için çıkan parçalar tokenizer sürümüne göre değişebilir).

### 2.5 BERT'in Embedding Layer'ı

- Token'lar encoder'a gitmeden önce model **üç ayrı embedding** yaratıp bunları toplar:
  - **Token Embeddings**: bağlamdan bağımsız kelime anlamı.
  - **Position Embeddings**: sequence içindeki konumu.
  - **Segment Embeddings**: Cümle A'yı Cümle B'den ayırmak için.

| Embedding Type | Purpose | Properties |
|---|---|---|
| Token Embeddings | Carries context-free word meaning | 30,522 vectors; Learnable |
| Position Embeddings | Encodes position within the sequence | Up to 512 positions; Learnable (BERT'te) |
| Segment Embeddings | Distinguishes Sentence A from Sentence B | Binary (0 or 1); for sentence-pair tasks |

- Final embedding bu üç yapının toplamından oluşur:

$$
x_i = E^{\text{token}}_{t_i} + E^{\text{segment}}_{s_i} + E^{\text{position}}_{i}
$$

  - $t_i$: $i$. pozisyondaki token'ın id'si, $s_i \in \{0, 1\}$: segment id, $i$: pozisyon. (BERT bu toplamdan sonra LayerNorm ve dropout uygular.)
- En sade hâliyle ($x = e + p$): positional embedding $p$ ile token embedding $e$ toplanır.

![Her token embedding'i e ile o pozisyonun positional vektörü p toplanır](../../../LLM/fig/p014_0.png)

![BERT input representation: Token + Segment + Position embeddings (Devlin et al., 2019, Şekil 2)](../../../LLM/fig/p014_1.png)

#### Sayısal örnek: "ayşe tatile çıktı, kıbrıs harekatı başladı"

Mimari: BERT tarzı (Token + Segment + Position toplamı). Gösterim kolay olsun diye vektörler 3 boyutlu.

**Adım 0 — Bu küsuratlı sayılar nereden geliyor? (Eğitilmiş matrisler)**

- Verilen sayılar insan tarafından yazılmaz; modelin devasa metinleri okuyarak "öğrendiği" ve güncellediği ağırlıklardır (parametreler).
- Modelin arka planında 3 tablo (matris) bulunur:

1. **Token sözlüğü** (örn. 30.000 kelime kapasiteli) — öğrenilmiş saf anlam vektörü:

| ID | Token | Vektör |
|---|---|---|
| 105 | "ayşe" | [ 0.40, −0.10, 0.80] |
| 412 | "tatile" | [−0.60, 0.70, 0.10] |
| 881 | "kıbrıs" | [ 0.90, −0.50, 0.30] |

2. **Segment tablosu** (sadece 2 satırlıktır: Cümle A ve Cümle B):

| Segment | Vektör | Anlamı |
|---|---|---|
| A (0) | [ 0.05, 0.05, −0.02] | 1. cümleye ait olma hissi |
| B (1) | [−0.08, −0.02, 0.06] | 2. cümleye ait olma hissi |

3. **Pozisyon tablosu** (örn. 512 satırlıktır; maksimum token sınırı):

| Sıra | Vektör | Anlamı |
|---|---|---|
| 1 | [−0.10, 0.20, 0.10] | Dizinin başında olma hissi |
| 2 | [ 0.15, −0.30, 0.40] | Dizinin ikinci kelimesi olma hissi |
| 5 | [ 0.50, 0.10, −0.20] | Dizinin ortalarında olma hissi |

**Adım 1 — Tokenizasyon ve cümle ayrımı**

| Sıra (Pozisyon) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| Token | [CLS] | ayşe | tatile | çıktı | [SEP] | kıbrıs | harekatı | başladı | [SEP] |
| Segment ID | A | A | A | A | A | B | B | B | B |

**Adım 2 — Vektörlerin çekilmesi (lookup) ve toplanması**

Model, her token için yukarıdaki 3 tablodan kendi kimliğine uyan satırları bulur ve bunları üst üste toplar.

| | "ayşe" (Poz. 1, Seg. A) | "tatile" (Poz. 2, Seg. A) | "kıbrıs" (Poz. 5, Seg. B) |
|---|---|---|---|
| Token tablosundan | [ 0.40, −0.10, 0.80] | [−0.60, 0.70, 0.10] | [ 0.90, −0.50, 0.30] |
| Segment tablosundan | [ 0.05, 0.05, −0.02] | [ 0.05, 0.05, −0.02] | [−0.08, −0.02, 0.06] (segment değişti) |
| Pozisyon tablosundan | [−0.10, 0.20, 0.10] | [ 0.15, −0.30, 0.40] | [ 0.50, 0.10, −0.20] (sıra değişti) |
| **Nihai girdi vektörü** | **[ 0.35, 0.15, 0.88]** | **[−0.40, 0.45, 0.48]** | **[ 1.32, −0.42, 0.16]** |

**Özet ve mantık**

- Model "kıbrıs" kelimesini salt [0.90, −0.50, 0.30] olarak görseydi, onun cümlenin neresinde olduğunu veya hangi cümleye ait olduğunu bilemezdi.
- Segment ve pozisyon tablolarından gelen "öğrenilmiş sayıları" bu saf anlama ekleyerek vektörü hafifçe yamultur/değiştirir. Bu sayede [1.32, −0.42, 0.16] vektörünün içinde şu üç bilgi aynı anda paketlenmiş olur:
  1. Ben anlamsal olarak "Kıbrıs"ım.
  2. Ben dizinin 5. elemanıyım.
  3. Ben 2. cümleye (Segment B) aidim.

Aynı toplama işlemi PyTorch ile:

```python
import torch
import torch.nn as nn

vocab_size, max_pos, n_segments, hidden = 30522, 512, 2, 768

tok_emb = nn.Embedding(vocab_size, hidden)   # Token Embeddings
pos_emb = nn.Embedding(max_pos, hidden)      # Position Embeddings (BERT'te learnable)
seg_emb = nn.Embedding(n_segments, hidden)   # Segment (token type) Embeddings

input_ids = torch.tensor([[101, 2026, 3899, 102, 2002, 7777, 102]])   # (batch=1, seq_len=7)
token_type_ids = torch.tensor([[0, 0, 0, 0, 1, 1, 1]])
positions = torch.arange(input_ids.size(1)).unsqueeze(0)              # [[0, 1, ..., 6]]

x = tok_emb(input_ids) + pos_emb(positions) + seg_emb(token_type_ids)
print(x.shape)   # torch.Size([1, 7, 768])
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (gerçek BERT'te toplamdan sonra LayerNorm ve dropout uygulanır; ağırlıklar burada rastgeledir).

- Sınavda karşına çıkabilecek bir senaryo: `BERT_in_class.ipynb` dosyasındaki gibi bir modelin `token_type_ids` çıktısının tamamen 0'lardan oluştuğunu görürsen, bu sana modelin **tek bir cümle** (single segment) işlediğini söyler; cümle çifti olsaydı ikinci cümlenin token'ları 1 olurdu.

### 2.6 Positional Encoding: kelime sırası neden kritik?

- RNN'lerin token'ları **sequential** (ardışık) olarak işlemesinden farklı olarak, Transformer'lar veriyi **paralel** işler; bu nedenle **positional information** (konum bilgisi) olmadan model "She was not satisfied" ile "She was satisfied not" cümlelerine tamamen aynı davranırdı (self-attention sıraya duyarsızdır: permutation-equivariant).
- Kelime sırası (word order) anlam için kritiktir; orijinal Transformer mimarisi konum bilgisini encode etmek için **sinusoidal functions** (sinüs ve kosinüs fonksiyonları) kullanır:

$$
PE_{(pos,\,2i)} = \sin\left(\frac{pos}{10000^{2i/d}}\right) \qquad PE_{(pos,\,2i+1)} = \cos\left(\frac{pos}{10000^{2i/d}}\right)
$$

  - $pos$: token'ın dizideki konumu, $i$: boyut çiftinin indeksi, $d$: model boyutu ($d_{\text{model}}$).
- Positional vector'ün her boyutu (dimension) farklı bir frekansta sinusoidal wave kullanır; **düşük boyutlar yüksek frekansa** (short wavelength), **yüksek boyutlar düşük frekansa** sahiptir (dalga boyları $2\pi$'den $10000 \cdot 2\pi$'ye geometrik artar).
- Bu yöntem, her pozisyon için modelin öğrenebileceği benzersiz bir "parmak izi" (**unique fingerprint**) yaratır.
- Sinusoidal encoding, birbirine yakın pozisyonların benzer encoding'lere sahip olmasını sağlar; ayrıca sabit bir $k$ ofseti için $PE_{pos+k}$, $PE_{pos}$'un **doğrusal bir transformasyonu** (linear transformation; aslında bir rotasyon) olarak yazılabilir. Bu, modelin göreli konumlara dikkat etmeyi kolayca öğrenmesini sağlar.
- Bu matematiksel zarafet, modelin eğitim sırasında görmediği uzunluktaki dizilere (sequence lengths) dahi genelleme yapabilmesine (**extrapolation**) olanak tanıyabilir (Vaswani et al. bunu bir hipotez olarak sunar).
- Dikkat: **BERT sinusoidal kullanmaz**, pozisyon embedding'lerini öğrenir (learned absolute position embeddings, en çok 512 pozisyon). Sinusoidal formül orijinal Transformer'a aittir.

```python
import math
import torch

def sinusoidal_positional_encoding(max_len: int, d_model: int) -> torch.Tensor:
    pe = torch.zeros(max_len, d_model)
    position = torch.arange(max_len).unsqueeze(1)                       # (max_len, 1)
    div_term = torch.exp(torch.arange(0, d_model, 2) * (-math.log(10000.0) / d_model))
    pe[:, 0::2] = torch.sin(position * div_term)                        # çift boyutlar
    pe[:, 1::2] = torch.cos(position * div_term)                        # tek boyutlar
    return pe

pe = sinusoidal_positional_encoding(max_len=512, d_model=768)
print(pe.shape)        # torch.Size([512, 768])
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (formülün doğrudan uygulamasıdır).

- Unutma ki `1_BERT_Lecture_Handout` belgesinde de vurgulandığı gibi, **Self-Attention** tek başına sadece bir "iletişim" (communication) mekanizmasıdır; toplanan bu bağlamsal bilginin anlamlandırılması ve karmaşık özelliklere dönüştürülmesi bir sonraki adım olan **FFN** katmanında gerçekleşir (Ünite 3).

### Sık yapılan hatalar / sınav tuzakları

- BERT'i "encoder-decoder" sanmak: BERT **encoder-only**'dir; GPT **decoder-only**'dir.
- `[CLS]`'in sadece bir "başlangıç işareti" olduğunu sanmak: son katmandaki temsili sequence-level görevlerde (classification, NSP) kullanılır.
- Position embedding'in BERT'te sinusoidal olduğunu sanmak: BERT'te **learned**'dır; bu yüzden 512 token sınırı serttir.
- Segment embedding'i position ile karıştırmak: segment sadece A/B (0/1) ayrımıdır.
- `token_type_ids` hepsi 0 → tek cümle girişi; ikinci cümle varsa 1'ler görünür.
- WordPiece'te `##` öneki olan parçaların ayrı kelime olduğunu sanmak: önceki parçanın devamıdır.

### Endüstride

- Hugging Face Hub'daki güncel model adı `google-bert/bert-base-uncased`'dır (`bert-base-uncased` kısa adı da yönlendirme ile çalışır).
- Understanding görevlerinde (classification, NER, retrieval embedding) encoder modeller hâlâ generative LLM'lerden daha hızlı ve ucuzdur; güncel encoder ailesinden RoBERTa, DeBERTa ve ModernBERT sık kullanılır. Türkçe için BERTurk (`dbmdz/bert-base-turkish-cased`) yaygındır.

### Pratik

#### Araya Pratik 2: BERT ve Encoder

**02-A — Kısa Hatırlatma**

- BERT encoder-only ve bidirectional çalışır; GPT gibi causal değildir.
- BERT-Base: 12 layer, 12 head, 768 hidden, yaklaşık 110M parametre.
- Input embedding = token + segment + position toplamıdır.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | Metin tokenlara ayrılır | [U02-P1: ______] |
| 2 | [CLS] ve [SEP] eklenir | [U02-P2: ______] |
| 3 | Token/segment/position embedding toplanır | [U02-P3: ______] |
| 4 | 12 encoder layer çalışır | [U02-P4: ______] |
| 5 | Task head fine-tune edilir | [U02-P5: ______] |

Cevap Anahtarı: P1=tokenization; P2=[CLS] / [SEP]; P3=embedding sum; P4=12; P5=classification / QA head

**02-B — Kritik Kodlar (Boşluklu)**

```python
import torch
from transformers import [U02-01: ____________], [U02-02: ____________]

texts = ['This model understands context.', 'This answer is wrong.']
labels = torch.tensor([1, 0])
tok = [U02-01: ____________].from_pretrained('bert-base-uncased')
model = [U02-02: ____________].from_pretrained(
    'bert-base-uncased',
    num_labels=[U02-03: ____________]
)
batch = tok(
    texts,
    return_tensors='pt',
    padding=[U02-04: ____________],
    truncation=[U02-05: ____________]
)
out = model(**batch, labels=labels)
loss = out.[U02-06: ____________]
logits = out.[U02-07: ____________]
```

Cevap Anahtarı: U02-01=AutoTokenizer; U02-02=AutoModelForSequenceClassification; U02-03=2; U02-04=True; U02-05=True; U02-06=loss; U02-07=logits

(Nottaki kodda `import torch` satırı eksikti; `torch.tensor` kullanıldığı için eklendi.)

**02-C — Output / Davranış Tahmini**

```python
tokens = ['[CLS]', 'i', 'love', 'nlp', '[SEP]']
hidden_size = 768
print(len(tokens))
print((len(tokens), hidden_size))
```

Cevap Anahtarı: `5`; `(5, 768)`

**Kod Hatası ve Nedeni**

```python
from transformers import AutoModel
model = AutoModel.from_pretrained('bert-base-uncased')
logits = model(**batch).logits
```

Cevap Anahtarı: `AutoModel` classification logits vermez (çıktısında `last_hidden_state` ve `pooler_output` vardır); task için `AutoModelForSequenceClassification` gibi head'li model gerekir.

**02-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | BERT ve Encoder konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | BERT encoder-only ve bidirectional çalışır; GPT gibi causal değildir. | | |
| 3 | BERT ve Encoder için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | BERT ve Encoder sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. BERT ve Encoder ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**02-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | BERT encoder-only ve bidirectional çalışır; GPT gibi causal değildir ________. |
| 2 | ________: 12 layer, 12 head, 768 hidden, yaklaşık 110M parametre. |
| 3 | Input embedding = token + segment + position toplamıdır ________. |
| 4 | BERT ve Encoder pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) kritik ifade; 2) BERT-Base; 3) kritik ifade; 4) embedding sum

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). *Attention Is All You Need.* NeurIPS. [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding.* NAACL. [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)
- Hugging Face Transformers, *BERT* model dokümantasyonu. [huggingface.co/docs/transformers/model_doc/bert](https://huggingface.co/docs/transformers/model_doc/bert)
- Alammar, J. (2018). *The Illustrated Transformer.* [jalammar.github.io/illustrated-transformer](https://jalammar.github.io/illustrated-transformer/) (notlardaki "Thinking Machines" şekillerinin kaynağı)
