---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 4 — BERT ile Downstream Tasks, Fine-Tuning ve Hugging Face"
language: tr
source: LLM/04_bert_finetuning_hf.md
covers:
  - "BERT'i downstream task'lara uyarlama: hangi input formatı, hangi output"
  - "Üç fine-tuning stratejisi (full, partial freezing, feature extraction) ve neden alt katmanlar dondurulur"
  - "Hugging Face Auto classes: `AutoConfig`, `AutoTokenizer`, `AutoModel`, `AutoModelFor...`"
  - "BERT pipeline'ının 5 adımı ve BERT'in neden metin üretemediği"
  - "Pooler Layer: `pooler_output` vs `last_hidden_state[:, 0, :]` vs mean pooling"
sections:
  - {line: 34, title: "4.1 BERT for Downstream Tasks"}
  - {line: 54, title: "4.2 Fine-Tuning Strategies"}
  - {line: 98, title: "4.3 BERT ile Çalışmak: Hugging Face Auto Classes"}
  - {line: 193, title: "4.4 BERT Pipeline: 5 adım"}
  - {line: 215, title: "4.5 Pooler Layer"}
  - {line: 283, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 292, title: "Endüstride"}
  - {line: 299, title: "Kaynaklar"}
---

## Ünite 4 — BERT ile Downstream Tasks, Fine-Tuning ve Hugging Face

**Bu bölümde:**

- BERT'i downstream task'lara uyarlama: hangi input formatı, hangi output
- Üç fine-tuning stratejisi (full, partial freezing, feature extraction) ve neden alt katmanlar dondurulur
- Hugging Face Auto classes: `AutoConfig`, `AutoTokenizer`, `AutoModel`, `AutoModelFor...`
- BERT pipeline'ının 5 adımı ve BERT'in neden metin üretemediği
- Pooler Layer: `pooler_output` vs `last_hidden_state[:, 0, :]` vs mean pooling

### 4.1 BERT for Downstream Tasks

Pre-trained BERT'in üzerine küçük bir task head eklenerek farklı görevler çözülür. Görev tipine göre input formatı ve output'un nereden okunduğu değişir:

| Task Type | Input Format | Output | Examples |
|---|---|---|---|
| Single Sentence Classification | `[CLS]` + sentence + `[SEP]` | `[CLS]`'tan class label | SST-2, CoLA |
| Sentence Pair Classification | `[CLS]` + sent A + `[SEP]` + sent B + `[SEP]` | `[CLS]`'tan class label | MNLI, QQP, MRPC |
| Question Answering | `[CLS]` + question + `[SEP]` + paragraph + `[SEP]` | Start/End span positions | SQuAD v1.1 |
| Token Classification | `[CLS]` + sentence + `[SEP]` | Her token için label | CoNLL-2003 NER |

- Sentence-pair görevlerinde iki cümleyi ayıran şey `[SEP]` token'ı ve segment embedding'leridir (A / B), Ünite 2'deki embedding layer'ı hatırla.
- QA'da model cevabı üretmez; paragraftaki cevabın **başlangıç ve bitiş token pozisyonlarını** tahmin eder (extractive QA).

Tablodaki dört satır, BERT paper'ındaki şu figürün birebir karşılığı: (a) ve (b)'de class label `[CLS]`'ın çıktısı $C$'den okunur; (c)'de paragraf token'ları üzerinde start/end span; (d)'de her token'ın kendi çıktısı $T_i$ bir NER etiketi (O, B-PER, ...) alır.

![BERT'i farklı görevlere fine-tune etmek: (a) sentence pair classification, (b) single sentence classification, (c) question answering (SQuAD), (d) single sentence tagging (CoNLL-2003 NER).](../../../LLM/fig/paper_devlin2019_fig4.png)

> Figür: Devlin et al. (2019), *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*, Figure 4 — [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)

### 4.2 Fine-Tuning Strategies

BERT'i fine-tune ederken **yeni eklenen layer (task head) her zaman eğitilir**. Pre-trained BERT gövdesi için 3 seçenek var:

| Strategy | What's Updated | Prediction Quality | Training Speed |
|---|---|---|---|
| Full fine-tuning | Tüm BERT layer'ları + classifier | Best | Slowest |
| Partial freezing | Üst BERT layer'ları + classifier | Good | Medium |
| Feature extraction | Sadece classifier (BERT frozen) | Lower | Fastest |

**Neden alt katmanları dondurmak (freezing lower layers) mantıklı?**

- Alt katmanlar genellikle genel dilbilgisel yapıları ve düşük seviyeli dil özelliklerini (**low-level linguistic features**) öğrenmiş durumdadır; bunlar her görevde aşağı yukarı aynıdır.
- Üst katmanlar ise daha çok anlamsal çıkarımlar ve göreve özgü özellikler (**task-specific semantic features**) üzerinde uzmanlaşır.
- Bu yüzden sadece üst katmanları eğitmek hem **convergence** (yakınsama) hızını artırır hem de kısıtlı işlem gücüyle yüksek performans almanı sağlar.

PyTorch'ta "dondurmak" = o parametrelerin `requires_grad` değerini `False` yapmak:

```python
from transformers import AutoModelForSequenceClassification

model = AutoModelForSequenceClassification.from_pretrained(
    "bert-base-uncased", num_labels=2
)

# Feature extraction: tüm BERT gövdesini dondur, sadece classifier eğitilsin
for param in model.bert.parameters():
    param.requires_grad = False

# Partial freezing: embeddings + ilk 8 encoder layer donuk, üst 4 layer + classifier eğitilir
for param in model.bert.parameters():
    param.requires_grad = True
for param in model.bert.embeddings.parameters():
    param.requires_grad = False
for layer in model.bert.encoder.layer[:8]:
    for param in layer.parameters():
        param.requires_grad = False

trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"trainable params: {trainable:,}")
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 4.3 BERT ile Çalışmak: Hugging Face Auto Classes

- Hugging Face, **Transformers** kütüphanesi aracılığıyla sunduğu **Auto classes** yapısı sayesinde, bir checkpoint adı üzerinden otomatik olarak doğru model mimarisini belirlemeni sağlar.

| Class | Purpose |
|---|---|
| `AutoConfig` | Sadece model configuration'ını yükler (weights yok) |
| `AutoTokenizer` | Model için doğru tokenizer'ı yükler |
| `AutoModel` | Task head'i olmayan base model (custom head / feature extraction için) |
| `AutoModelForSequenceClassification` | Base model + classification head (text classification) |
| `AutoModelForTokenClassification` | Base model + per-token head (NER, POS tagging) |
| `AutoModelForQuestionAnswering` | Base model + start/end span head (QA) |
| `AutoModelForMaskedLM` | Base model + MLM head (BERT-style pre-training) |
| `AutoModelForCausalLM` | Base model + next-token prediction head (GPT-style) |

- `AutoConfig` sadece modelin yapılandırma bilgilerini (configuration) yüklerken, `AutoTokenizer` ilgili model için optimize edilmiş doğru tokenizer yapısını getirir.
- `AutoModel`, modelin en saf halini, yani herhangi bir task head içermeyen base model yapısını yükler; bu sınıf sana **raw hidden states** çıktılarını verir.
- Amacın kendi özelleşmiş mimarini kurmak (**custom head**) veya kelime temsillerini dışarı aktarmak (**embedding extraction**) ise `AutoModel` kullanmalısın.
- `AutoModelForSequenceClassification` (metin sınıflandırma), `AutoModelForTokenClassification` (NER, POS tagging) ve `AutoModelForQuestionAnswering` (extractive QA) gibi sınıflar base model üzerine eklenmiş göreve özel katmanlarla birlikte gelir.
- `AutoModelForMaskedLM` BERT-stili Masked Language Modeling eğitimleri için kullanılırken, `AutoModelForCausalLM` GPT-stili next-token prediction görevleri için tasarlanmıştır.
- Standart bir fine-tuning süreci yürütüyorsan, task-specific head içeren ve **etiketler verildiğinde loss hesaplamasını otomatik yapan** `AutoModelFor...` sınıflarını tercih etmek en profesyonel yaklaşımdır (`labels=` verirsen çıktıda `loss` da gelir).

Hugging Face'in text classification rehberinden, DistilBERT'i IMDb üzerinde fine-tune eden akış (tokenize → collator → model → Trainer):

```python
from datasets import load_dataset
from transformers import AutoTokenizer, DataCollatorWithPadding

imdb = load_dataset("stanfordnlp/imdb")
tokenizer = AutoTokenizer.from_pretrained("distilbert/distilbert-base-uncased")

def preprocess_function(examples):
    return tokenizer(examples["text"], truncation=True)

tokenized_imdb = imdb.map(preprocess_function, batched=True)
data_collator = DataCollatorWithPadding(tokenizer=tokenizer)
```

```python
from transformers import AutoModelForSequenceClassification, TrainingArguments, Trainer

id2label = {0: "NEGATIVE", 1: "POSITIVE"}
label2id = {"NEGATIVE": 0, "POSITIVE": 1}

model = AutoModelForSequenceClassification.from_pretrained(
    "distilbert/distilbert-base-uncased", num_labels=2, id2label=id2label, label2id=label2id
)

training_args = TrainingArguments(
    output_dir="my_awesome_model",
    learning_rate=2e-5,
    per_device_train_batch_size=16,
    per_device_eval_batch_size=16,
    num_train_epochs=2,
    weight_decay=0.01,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    push_to_hub=True,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_imdb["train"],
    eval_dataset=tokenized_imdb["test"],
    processing_class=tokenizer,
    data_collator=data_collator,
    compute_metrics=compute_metrics,
)

trainer.train()
```

> Kaynak: [Text classification — Hugging Face Transformers docs](https://huggingface.co/docs/transformers/tasks/sequence_classification) — transformers `main`, [docs/source/en/tasks/sequence_classification.md](https://github.com/huggingface/transformers/blob/1d95f4f02a6d2dbfbbe5373b8af2325449259d3a/docs/source/en/tasks/sequence_classification.md) (`>>>` prompt'ları kaldırıldı; `compute_metrics` aynı sayfada `evaluate.load("accuracy")` ile tanımlanıyor)

Eğitilmiş modelle inference (logits → argmax → label):

```python
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

tokenizer = AutoTokenizer.from_pretrained("stevhliu/my_awesome_model")
inputs = tokenizer(text, return_tensors="pt")

model = AutoModelForSequenceClassification.from_pretrained("stevhliu/my_awesome_model")
with torch.no_grad():
    logits = model(**inputs).logits

predicted_class_id = logits.argmax().item()
model.config.id2label[predicted_class_id]
```

> Kaynak: [Text classification — Inference](https://huggingface.co/docs/transformers/tasks/sequence_classification#inference) — transformers `main`, aynı dosya

### 4.4 BERT Pipeline: 5 adım

1. **Tokenize:** Metin WordPiece token birimlerine ayrılır, başına `[CLS]` ve sonuna `[SEP]` özel token'ları eklenir.
2. **Embed:** Token, Position ve Segment embedding vektörleri toplanarak başlangıç temsilleri oluşturulur.
3. **Encode (×12):** Veri 12 katman boyunca Self-Attention (iletişim) ve FFN (hesaplama) döngüsünden geçerek zenginleşir.
4. **Pre-train:** Model devasa veri kümelerinde MLM ve NSP görevleriyle dili genel olarak öğrenir.
5. **Fine-tune:** Göreve özel bir task head eklenerek etiketli verilerle model spesifik bir uzmanlığa kavuşturulur.

Adım 4 ve 5'in resmi: solda etiketsiz cümle çiftleriyle MLM + NSP pre-training, sağda aynı ağırlıklarla başlayıp (kesikli oklar) MNLI, NER, SQuAD gibi görevlere ayrı ayrı fine-tuning. Çıktı katmanı dışında mimari iki aşamada da aynıdır.

![BERT'in pre-training (MLM + NSP, etiketsiz A/B cümle çifti) ve fine-tuning (aynı pre-trained parametrelerle MNLI / NER / SQuAD) aşamaları.](../../../LLM/fig/paper_devlin2019_fig1.png)

> Figür: Devlin et al. (2019), *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*, Figure 1 — [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)

**İki önemli design reasoning hatırlatması:**

- **FFN olmasaydı:** Her encoder layer'dan FFN'i çıkarıp sadece Multi-Head Attention bırakırsan, model sadece mevcut vektörlerin ağırlıklı ortalamasını (**weighted average**) alabilir; bu matematiksel olarak bir **linear combination** olduğu için model temelden yeni özellikler inşa edemez.
  - Boya analojisi: Attention kırmızı ve mavi boyayı karıştırabilir ama asla niteliksel olarak farklı bir renk olan yeşili elde edemez; FFN ise içindeki nonlinear **GELU** activation sayesinde o "yeşil" rengi, yani girişlerin basit bir karışımından farklı olan karmaşık anlamsal özellikleri üretebilir (bkz. Ünite 3.5).
- **BERT neden metin üretemez?** BERT mimarisi gereği **bidirectional** (çift yönlü) attention kullanır. Bir kelimeyi üretirken dizideki "gelecek" kelimeleri de görmesi, eğitim sırasında modelin **kopya çekmesine (cheating)** yol açar.
  - GPT modelleri bu sorunu sadece geçmiş token'ları görmeye izin veren **causal masking** (soldan sağa) mekanizmasıyla çözer (Ünite 5).
  - BERT tüm token'ları aynı anda gördüğü için ancak maskelenmiş boşlukları doldurma veya **anlama (understanding)** görevlerinde başarılıdır.

### 4.5 Pooler Layer

- **Pooler Layer**, `[CLS]` token'ının final hidden state'i üzerine gelen ve **Tanh** activation ile çalışan tek bir linear layer'dır (768 → 768).
- Matematiksel işleyişi:

$$
\text{pooler\_output} = \tanh\left(W\, h_{[\text{CLS}]} + b\right)
$$

  - $h_{[\text{CLS}]} \in \mathbb{R}^{768}$: son encoder layer'daki `[CLS]` vektörü; $W \in \mathbb{R}^{768 \times 768}$, $b \in \mathbb{R}^{768}$: öğrenilen ağırlık ve bias.

Hugging Face'in BERT implementasyonundaki pooler tam olarak budur:

```python
class BertPooler(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.dense = nn.Linear(config.hidden_size, config.hidden_size)
        self.activation = nn.Tanh()

    def forward(self, hidden_states: torch.Tensor) -> torch.Tensor:
        # We "pool" the model by simply taking the hidden state corresponding
        # to the first token.
        first_token_tensor = hidden_states[:, 0]
        pooled_output = self.dense(first_token_tensor)
        pooled_output = self.activation(pooled_output)
        return pooled_output
```

> Kaynak: [modeling_bert.py — BertPooler](https://github.com/huggingface/transformers/blob/1d95f4f02a6d2dbfbbe5373b8af2325449259d3a/src/transformers/models/bert/modeling_bert.py#L455-L467) — huggingface/transformers, `src/transformers/models/bert/modeling_bert.py`

- **Tasarım amacı:** Pre-training'deki **Next Sentence Prediction (NSP)** görevi. Burada `[CLS]` token'ı **sequence-level summary** (dizi seviyesinde özet) görevi görür; pooler bu bilgiyi **fixed-size vector** yapısına dönüştürür.
- "AutoModel kullanırken ortada bir NSP kafası yoksa neden hâlâ pooler karşımıza çıkıyor?" Cevap: Bu katman **pre-trained weights paketinin bir parçasıdır**; eğitim sırasında her şeyle birlikte kaydedildiği için modeli yüklediğinde otomatik olarak gelir.
- `BertModel`'in forward pass'i iki kritik çıktı döndürür:

| Çıktı | İçerik | Shape |
|---|---|---|
| `last_hidden_state` | Dizideki tüm token'ların temsilleri | `(batch, seq_len, 768)` |
| `pooler_output` | Pooler'dan geçmiş (transforme edilmiş) `[CLS]` | `(batch, 768)` |

- `AutoModelForSequenceClassification` kullandığında, BERT için classification head varsayılan olarak bu `pooler_output`'un üzerine inşa edilir (dropout + linear).
- Ancak pratikte birçok uzman pooler'ı **ignore eder** veya yerine **mean pooling** yapar; çünkü pooler sadece NSP görevi için optimize edilmiştir ve her downstream task için en iyi sonucu vermeyebilir.
- Design reasoning için önemli: **Sentence-BERT (SBERT)** pooler yerine mean pooling kullanarak çok daha başarılı sentence embeddings elde eder (Reimers & Gurevych, 2019); tüm token'ların ortalamasını almak, bazen tek bir transforme edilmiş token'dan daha zengin bir anlamsal temsil sunar (Ünite 7'de ayrıntı).
- Sınavda bir kodda `outputs.pooler_output` yerine `outputs.last_hidden_state[:, 0, :]` (yani ham `[CLS]` hali) görürsen, bunun pooler'ın sınırlayıcı etkisinden kaçınmak için yapılmış **bilinçli bir tercih** olduğunu hatırla.

```python
import torch
from transformers import AutoTokenizer, AutoModel

tok = AutoTokenizer.from_pretrained("bert-base-uncased")
model = AutoModel.from_pretrained("bert-base-uncased")

enc = tok(["the bank of the river", "I deposited cash at the bank"],
          padding=True, return_tensors="pt")
with torch.no_grad():
    out = model(**enc)

print(out.last_hidden_state.shape)   # (2, seq_len, 768)
print(out.pooler_output.shape)       # (2, 768)  -> Tanh(W h_CLS + b)
cls_raw = out.last_hidden_state[:, 0, :]          # ham [CLS], pooler'sız

mask = enc["attention_mask"].unsqueeze(-1).float()  # padding'i ortalamaya katma
mean_pooled = (out.last_hidden_state * mask).sum(1) / mask.sum(1)
print(cls_raw.shape, mean_pooled.shape)           # (2, 768) (2, 768)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### Sık yapılan hatalar / sınav tuzakları

- "Feature extraction'da hiçbir şey eğitilmez" demek: task head (classifier) **her zaman** eğitilir; donan BERT gövdesidir.
- `AutoModel` ile sınıflandırma yapmaya çalışmak: `logits` vermez, sadece hidden state'ler verir; head'li `AutoModelFor...` gerekir.
- `pooler_output`'u `[CLS]`'ın ham hali sanmak: ham hali `last_hidden_state[:, 0, :]`; pooler ayrıca Linear + Tanh uygular.
- Mean pooling'de `attention_mask`'ı kullanmamak: padding token'ları ortalamayı bozar.
- QA head'inin cevabı "ürettiğini" sanmak: sadece start/end indekslerini tahmin eder.
- BERT'in metin üretebileceğini düşünmek: bidirectional attention yüzünden causal generation için uygun değildir.

### Endüstride

- Fine-tuning pratikte `Trainer` (veya `accelerate` ile kendi loop'un) üzerinden yapılır; dinamik padding için `DataCollatorWithPadding`, metrik için `evaluate`.
- Sınırlı GPU'da full fine-tuning yerine partial freezing veya PEFT/LoRA (Ünite 11) tercih edilir.
- Hızlı prototip için `pipeline("sentiment-analysis", model=...)` tek satırda inference verir.
- Sentence embedding gerekiyorsa ham BERT pooler yerine `sentence-transformers` modelleri (mean pooling ile eğitilmiş) kullanılır.

### Kaynaklar

- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding.* NAACL. [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)
- Reimers, N., & Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.* EMNLP. [arXiv:1908.10084](https://arxiv.org/abs/1908.10084)
- Rajpurkar, P., et al. (2016). *SQuAD: 100,000+ Questions for Machine Comprehension of Text.* EMNLP. [arXiv:1606.05250](https://arxiv.org/abs/1606.05250)
- Wang, A., et al. (2018). *GLUE: A Multi-Task Benchmark and Analysis Platform for Natural Language Understanding.* [arXiv:1804.07461](https://arxiv.org/abs/1804.07461)
- Hugging Face Transformers dokümantasyonu: [Auto Classes](https://huggingface.co/docs/transformers/model_doc/auto), [Text classification](https://huggingface.co/docs/transformers/tasks/sequence_classification)
