---
course: NLP
course_title: "Natural Language Processing"
title: "Week 12 (devam) — Masked Language Models, Prompting and Alignment"
language: tr
source: NLP/29_week12_mlm_prompting_alignment.md
covers:
  - "Masked language models (MLM) ve BERT: bidirectional encoder, masking, transfer learning, contextual embeddings."
  - "Causal vs bidirectional LM'ler; contextual embedding'lerle word sense disambiguation (WSD)."
  - "Prompting: prompt template'leri, kısıtlı template'ler, zero-/few-shot prompting, demonstration seçimi."
  - "Alignment: instruction tuning (SFT), instruction tuning veri setleri ve değerlendirme; chain-of-thought; automatic prompt optimization."
  - "İnsan geri bildirimiyle hizalama: RLHF ve DPO."
  - "Hugging Face `fill-mask` pipeline, BERT contextual embedding örneği ve TRL `DPOTrainer`."
sections:
  - {line: 41, title: "Masked Language Models (MLMs)"}
  - {line: 81, title: "Causal vs bidirectional masked LMs"}
  - {line: 94, title: "Word sense disambiguation (WSD)"}
  - {line: 159, title: "Model alignment and prompting"}
  - {line: 228, title: "Alignment"}
  - {line: 302, title: "Using human feedback to align"}
  - {line: 355, title: "Learning goals (Week 12) — revisited"}
  - {line: 363, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 373, title: "Endüstride"}
  - {line: 380, title: "Pratik"}
  - {line: 391, title: "Kaynaklar"}
---

## Week 12 (devam) — Masked Language Models, Prompting and Alignment

**Bu bölümde:**

- Masked language models (MLM) ve BERT: bidirectional encoder, masking, transfer learning, contextual embeddings.
- Causal vs bidirectional LM'ler; contextual embedding'lerle word sense disambiguation (WSD).
- Prompting: prompt template'leri, kısıtlı template'ler, zero-/few-shot prompting, demonstration seçimi.
- Alignment: instruction tuning (SFT), instruction tuning veri setleri ve değerlendirme; chain-of-thought; automatic prompt optimization.
- İnsan geri bildirimiyle hizalama: RLHF ve DPO.
- Hugging Face `fill-mask` pipeline, BERT contextual embedding örneği ve TRL `DPOTrainer`.

> Bu bölüm için öğrencinin kendi notu yok; içerik Week 12 slaytlarının ikinci yarısından (J&M Chapters 8–9 figürleri) yazıldı.

### Masked Language Models (MLMs)

- Şimdiye kadar konuştuğumuz transformer mimarisi **causal** (soldan sağa) modellerdi:
    - Attention soldan sağaydı.
    - Mevcut kelimenin tahmini **sadece geçmiş** kelimelere dayanıyordu.
- Başka bir LM türü: **bidirectional transformer encoders**.
- **BERT** — Devlin et al., 2019 (*Bidirectional Encoder Representations from Transformers*).

#### BERT

- **Masked language modeling** ile eğitilir:
    - Mevcut kelimeyi tahmin etmek için sadece geçmişe değil, **gelecekteki kelimelere de** bakarız.
    - Mevcut kelimeyi **maskeleriz** → masked LMs. (Bir cümlede kelimelerin rastgele %15'i seçilir; bunların %80'i `[MASK]`, %10'u rastgele bir kelime, %10'u değişmeden bırakılır; model bu pozisyonlardaki orijinal kelimeyi tahmin eder.)
- **Transfer learning** için kullanılır — bir görevden bilgi edinip yeni bir görevi çözmek için uygulamak:
    - Pretraining ile language model öğren.
    - NER gibi bir **downstream** görev için finetune et.

$$
L_{MLM} = -\frac{1}{|M|} \sum_{i \in M} \log P(x_i \mid \mathbf{h}^L_i)
$$

- $M$: maskelenmiş pozisyonlar kümesi; $\mathbf{h}^L_i$: son katmanın $i$. pozisyondaki (iki yönlü bağlamı görmüş) çıktısı.

![BERT'in iki aşaması: solda pre-training (Masked LM ve NSP ile, etiketsiz cümle çiftleri), sağda aynı mimarinin MNLI, NER, SQuAD gibi görevlere fine-tuning'i; sadece çıktı katmanları değişiyor.](../../../NLP/fig/nlpB_paper_devlin2019_fig1.png)

> Figür: Devlin et al. (2019), *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*, Figure 1 — [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)

- Figürde soldaki pre-training kutusunda iki hedef var: **Mask LM** (yukarıdaki $L_{MLM}$) ve **NSP** (Next Sentence Prediction: B cümlesi gerçekten A'nın devamı mı? — [CLS] çıktısı $C$ ile). Sağda aynı ağırlıklar downstream görevlere taşınıyor: transfer learning'in tam resmi. (NSP'nin faydası sonradan tartışmalı çıktı; RoBERTa onu kaldırdı.)

![BERT input temsili: her token'ın girdisi token embedding + segment embedding (E_A / E_B) + position embedding toplamı; [CLS] başta, [SEP] cümle sonlarında; "playing" WordPiece ile play + ##ing'e bölünmüş.](../../../NLP/fig/nlpB_paper_devlin2019_fig2.png)

> Figür: Devlin et al. (2019), Figure 2 — [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)

#### BERT ve contextual embeddings

- BERT **contextual embedding**'leri de yaygınlaştırdı.
- Hatırla: Word2Vec de bir kelimenin embedding'ini oluştururken **gelecekteki** (sağdaki) kelimelere bakıyordu (pencere iki yönlü).
- Ama Word2Vec embedding'leri **static**'ti.
- BERT'te bir kelime **farklı bağlamda farklı vektörle** temsil edilir.

### Causal vs bidirectional masked LMs

| | Causal (decoder-only) | Bidirectional (encoder-only, MLM) |
|---|---|---|
| Attention | Sadece sol bağlam ($j \le i$) | Tüm cümle |
| Eğitim | Next word prediction | Masked word prediction |
| Tipik kullanım | **Generative** görevler | **Interpretative** görevler (sınıflandırma, NER, embedding) |
| Örnek | GPT, Llama | BERT, RoBERTa |

- Causal transformer'ların da contextual embedding'leri var; ama **temsil (representation) olarak bidirectional embedding'ler çok daha iyi çalışır** (her token iki tarafı da görmüş).

![a) Causal self-attention layer: $a_3$ sadece $x_1..x_3$'e bakar; b) Bidirectional self-attention layer: $a_3$ tüm $x_1..x_5$'e bakar — J&M Chapter 9](../../../NLP/fig/nlpB_causal_vs_bidir.png)

### Word sense disambiguation (WSD)

- Daha önce bahsetmiştik: bir kelimenin **birden fazla anlamı (sense)** olabilir.
- **WSD:** aynı kelimenin bu anlamlarını ayırt etme görevi.
- **Contextual embedding'ler bu problemi çözebilir:** aynı kelimenin farklı anlamları embedding uzayında **farklı kümelere** düşer.

![BERT contextual embedding'leri (UMAP ile 2D): *die* kelimesi — Almanca article, "tek kişi ölür", "çok kişi ölür" ve "zar" anlamları ayrı kümelerde — Coenen et al. (2019), J&M Figure 11.6](../../../NLP/fig/nlpB_bert_die_umap.png)

- Basit WSD yöntemi (1-nearest-neighbor): etiketli corpus'taki her sense için ortalama contextual embedding'i hesapla; yeni bir kullanımın embedding'ine **cosine** olarak en yakın sense'i seç.

#### MLM in code

Hugging Face `fill-mask` pipeline'ı (RoBERTa tabanlı bir MLM; RoBERTa'da mask token'ı `<mask>`, BERT'te `[MASK]`):

```py
>>> text = "The Milky Way is a <mask> galaxy."
```

```py
>>> from transformers import pipeline

>>> mask_filler = pipeline("fill-mask", "username/my_awesome_eli5_mlm_model")
>>> mask_filler(text, top_k=3)
[{'score': 0.5150994658470154,
  'token': 21300,
  'token_str': ' spiral',
  'sequence': 'The Milky Way is a spiral galaxy.'},
 {'score': 0.07087188959121704,
  'token': 2232,
  'token_str': ' massive',
  'sequence': 'The Milky Way is a massive galaxy.'},
 {'score': 0.06434620916843414,
  'token': 650,
  'token_str': ' small',
  'sequence': 'The Milky Way is a small galaxy.'}]
```

> Kaynak: [Masked language modeling — Hugging Face Transformers docs](https://huggingface.co/docs/transformers/tasks/masked_language_modeling) — [huggingface/transformers, docs/source/en/tasks/masked_language_modeling.md, L267-L290](https://github.com/huggingface/transformers/blob/11bdab8bc2c8cea8bd7d34eb3fdc4e64f969333d/docs/source/en/tasks/masked_language_modeling.md#L267-L290) (model adı guide'da eğitilen örnek model; hazır bir model için `"distilbert/distilroberta-base"` verilebilir)

Contextual embedding'lerin WSD'ye nasıl yardım ettiğini gösteren küçük bir deney:

```python
import torch
from transformers import AutoTokenizer, AutoModel

tok = AutoTokenizer.from_pretrained("bert-base-uncased")
model = AutoModel.from_pretrained("bert-base-uncased")

def word_vec(sentence, word):
    enc = tok(sentence, return_tensors="pt")
    with torch.no_grad():
        h = model(**enc).last_hidden_state[0]          # (seq_len, 768)
    idx = enc.input_ids[0].tolist().index(tok.convert_tokens_to_ids(word))
    return h[idx]

river = word_vec("we sat on the bank of the river", "bank")
money = word_vec("i deposited cash at the bank", "bank")
money2 = word_vec("the bank approved my loan", "bank")

cos = torch.nn.functional.cosine_similarity
print(cos(money, money2, dim=0), cos(money, river, dim=0))  # ilki daha yüksek olmalı
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (`AutoModel`/`last_hidden_state` API'si HF docs'taki standart kullanım). Static Word2Vec'te üç *bank* vektörü **aynı** olurdu.

### Model alignment and prompting

#### Prompting

- LLM'lere **onlarla konuşarak** iş yaptırmak.
- Ne istediğini makine dili yerine **doğal dilde** anlat; bu talimatlara **prompt** denir.
- Prompting **conditional generation**'a dayanır.
- Prompt'lar metin üretmek için kullanılır ama bir **öğrenme sinyali** olarak da kullanılabilir (örneklerle).
- Prompting'e **in-context learning** de denir — modelin ağırlıkları değişmeden, bağlamdaki bilgiden "öğrenmesi".
- **Tanım:** LM'e verilen ve LM'in ona koşullu olarak iteratif token ürettiği metin string'i. LLM'leri kullanıcı hedeflerine yönlendirir.
- Etkili prompt'ları bulmaya **prompt engineering** denir.

#### Prompt templates

- Her seferinde yeni prompt yazmak yerine **template** kullan.
- Prompt'lar **belirsizliği azaltmalı** ve rastgele üretimi istenen çıktıya götürecek şekilde **kısıtlamalı**.

| Görev | Template |
|---|---|
| Summarization | `{input} ; tldr;` |
| Translation | `{input} ; translate to French:` |
| Sentiment | `{input}; Overall, it was` |
| Fine-grained sentiment | `{input}; What aspects were important in this review?` |

**More restricted template** — review + tamamlanmamış bir ifade (cevap uzayını iki seçeneğe daraltır):

```text
Human: Do you think that "input" has negative or positive sentiment?
Choices:
(P) Positive
(N) Negative

Assistant: I believe the best answer is: (
```

- Model sadece `P` veya `N` üretmeye zorlanıyor; çıktıyı parse etmek kolaylaşıyor.

#### Few-shot prompting

- **Demonstration'lardan öğrenme:** etiketli örnekler ver.
- **Zero-shot prompting:** LLM'e hiç örnek verilmez.
- Görevin tanımından sonra bazı **örnek cevaplar** ver — modelin ağırlıkları değişmez (bu bir finetuning değil, **in-context** öğrenme), ama çıktılar örneklere göre şekillenir.
- **Birkaç örnek genelde yeterli**; performanstaki en büyük artış **ilk örnekten** gelir.
- **Yanlış etiketli örnekler bile** sistemi iyileştirebilir (Min et al., 2022) — önemli olan bir **demo ve format** vermek.
- **Örnekler nasıl seçilir?**
    - Mevcut input'a **benzer** demonstration'lar performansı artırır (ör. embedding benzerliğiyle retrieval).
    - En iyi seçim genelde yine **eğitim setine** bakarak yapılır: test performansını en çok artıran demonstration kümesini seç.

```text
Classify the sentiment of the review as Positive or Negative.

Review: The food was cold and the waiter was rude.
Sentiment: Negative

Review: Best pizza I have had in years!
Sentiment: Positive

Review: I like Jackie Chan.
Sentiment:
```

> Not: bu prompt örneği dokümantasyondan değil, açıklama amaçlı yazıldı (2-shot).

![GPT-3'te zero-shot, one-shot ve few-shot in-context learning (sadece görev tanımı ve örnekler prompt'ta, gradient update yok) ile geleneksel fine-tuning'in (her örnekte gradient update) karşılaştırması; görev İngilizce→Fransızca çeviri.](../../../NLP/fig/nlpB_paper_brown2020_fig2_1.png)

> Figür: Brown et al. (2020), *Language Models are Few-Shot Learners*, Figure 2.1 — [arXiv:2005.14165](https://arxiv.org/abs/2005.14165)

- Figürün sol sütunu bu bölümün özeti: zero/one/few-shot arasındaki tek fark prompt'taki **örnek sayısı**; hepsinde "No gradient updates are performed". Sağ sütun (fine-tuning) ise her örnekte ağırlıkları güncelliyor — "few-shot prompting finetuning değildir" tuzağının görsel cevabı.

### Alignment

- Basit prompting LLM'lere birçok görevde yardım ediyor.
- Ama GPT ile ilk çalışmalar gösterdi ki LLM **niyeti (intent) önemsemiyor**; sonraki kelimeyi tahmin etmek için nedensel bağlantılara dayanıyor (ör. "Explain X to a 6 year old" → başka benzer sorular üretmeye devam edebilir).
- LLM'lerin performansını artırmak için **ek eğitim** gerekiyor.
- LLM'ler ayrıca daha önce anlatıldığı gibi **zararlı** olabilir: misinformation, toxicity, abuse, ayrımcılık vb.
- Bu zararlı üretimleri önlemeye yönelik son girişimler: **model alignment** — LLM'leri **insan değerleriyle hizalamak**: **helpful** ve **non-harmful** olmak.
- İki yol:
    - **SFT** (supervised finetuning — finetuning kısmında gördük; instruction tuning).
    - **Preference alignment** — **RLHF** (Reinforcement Learning from Human Feedback), DPO.

#### Instruction tuning

- Pretrained bir **base** LLM al.
- Çeşitli görevler için **talimatları takip etmeyi** öğret.
- **Talimat + cevap** corpus'uyla finetune et (next-word prediction loss, cevap token'ları üzerinde).
- Bir tür **meta-learning**: talimat takip etme yeteneğini **genel olarak** geliştirir (görülmemiş görevlere de).
- Talimatlar uzun olabilir ve cevap biçimine dair ayrıntılı kısıtlar içerebilir.
- Instruction tuning **veri setleri** oluşturuldu (FLAN, Super-NaturalInstructions, Alpaca, Dolly vb.).

#### Instruction tuning datasets — dört yol

1. İnsanların doğrudan örnek yazması (ör. Dolly, OpenAssistant).
2. Yıllardır NLP görevleri için kullanılan **supervised eğitim verisini** derlemek (template'lerle talimata çevirmek — ör. FLAN).
3. Crowdworker'lara verilen **annotation guideline**'larını prompt olarak kullanmak (Natural Instructions).
4. Her aşamada **dil modellerinden** yardım almak — üretilen örnekleri **elle gözden geçirip** veri setine eklemek (ör. Self-Instruct, Alpaca).

#### Evaluation of instruction-tuned models

- Amaç: talimat takip etmeyi öğrenmek → model **görmediği talimatlarda** nasıl performans gösteriyor?
- **Yöntem: leave-one-out:** bir görevi eğitimden çıkar, onda test et.
- Büyük instruction-tuning veri setlerinde görevler arasında **örtüşme** var (benzer görevler sızıntı yapar).
- Çözüm: görevleri benzerliğe göre **kümele** ve leave-one-out'u tek tek görevlere değil **kümelere** uygula (FLAN'daki task cluster'lar).

#### Chain-of-thought prompting

- LLM'lerin performansını artırmaya yönelik son yaklaşımlardan.
- Karmaşık görevleri **adımlara böl**.
- Her few-shot demonstration örneğinde **akıl yürütmenin ayrıntılarını** ver.
- Bu insanlar için işe yarıyor — LLM'ler için de işe yarar mı?
- Son araştırmalar bu akıl yürütme adımlarının **zor görevlerde** (aritmetik, çok adımlı mantık) performansı artırdığını gösteriyor (Wei et al., 2022).

```text
Q: Roger has 5 tennis balls. He buys 2 more cans of tennis balls. Each can has 3 tennis balls.
How many tennis balls does he have now?
A: Roger started with 5 balls. 2 cans of 3 tennis balls each is 6 tennis balls. 5 + 6 = 11.
The answer is 11.
```

> Not: Wei et al. (2022) Figure 1'deki chain-of-thought demonstration'ının kısaltılmış hâli; açıklama amaçlı yeniden yazıldı.

![Standard prompting ile chain-of-thought prompting: aynı soru için standart few-shot örnekte sadece cevap var ve model yanlış cevap (27) veriyor; CoT örneğinde ara adımlar yazılı ve model de adım adım ilerleyip doğru cevabı (9) buluyor.](../../../NLP/fig/nlpB_paper_wei2022_fig1.png)

> Figür: Wei et al. (2022), *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*, Figure 1 — [arXiv:2201.11903](https://arxiv.org/abs/2201.11903)

- Figürde iki prompt'taki tek fark, demonstration cevabındaki mavi vurgulu akıl yürütme cümlesi; model bu formatı taklit edip kendi ara adımlarını (yeşil) üretiyor. Paper'a göre bu etki ancak yeterince büyük modellerde (~100B parametre civarı) belirgin.

#### Automatic prompt optimization

- Performansı **en çok artıran prompt'u** bul.
- Bir tür **iterative improvement search**:
    - Bir **başlangıç durumu** (start state — ilk prompt),
    - Bir **skor metriği**,
    - Bir **genişletme (expansion) yöntemi** (prompt'u parafraz etmek, LLM'e "daha iyi bir prompt yaz" demek vb.).
- Doğal dil çok karmaşık — aynı şey birçok şekilde ifade edilebilir → arama uzayı devasa.
- **Beam search** çözüm uzayında: sabit genişlikte bir kuyrukla breadth-first.

**Candidate scoring:**

- Aday prompt'ların performansını ölç → **execution accuracy**'ye göre.
- Prompt + eğitim verisinden input → decoder → output'u eğitim label'ıyla karşılaştır.
- Sınıflandırmada bu karşılaştırma **binary** (doğru/yanlış).
- Summarization, translation için **BERTScore**, **BLEU** veya **ROUGE**.

### Using human feedback to align

- **RLHF** — Reinforcement Learning from Human Feedback (Christiano et al., 2017; Ouyang et al., 2022):
    1. Prompt'lar ve modelin bunlara ürettiği çıktılardan bir veri seti oluştur.
    2. Çıktıları **insan annotator'lara** değerlendirt (genelde iki cevaptan hangisini tercih ettiklerini sor).
    3. Bu tercihlerden bir **reward model** eğit.
    4. RL (genelde PPO) ile LLM'i reward'ı **maksimize** edecek şekilde güncelle; orijinal modelden fazla uzaklaşmasın diye KL cezası ekle.

![InstructGPT'nin üç adımı: (1) demonstration verisiyle SFT, (2) insanların model çıktılarını sıraladığı karşılaştırma verisiyle reward model (RM) eğitimi, (3) RM'nin ödülüyle policy'nin PPO ile optimize edilmesi.](../../../NLP/fig/nlpB_paper_ouyang2022_fig2.png)

> Figür: Ouyang et al. (2022), *Training language models to follow instructions with human feedback*, Figure 2 — [arXiv:2203.02155](https://arxiv.org/abs/2203.02155)

- Figürdeki adımlar yukarıdaki listeye birebir oturuyor: Step 1 = instruction tuning (SFT), Step 2 = tercihlerden reward model (labeler çıktıları D > C > A = B diye sıralıyor), Step 3 = RL (PPO) ile reward maksimizasyonu. Yani pratikteki pipeline **pretraining → SFT → RLHF**.
- **DPO** — Direct Preference Optimization (Rafailov et al., 2023).

#### Direct Preference Optimization (DPO)

- RL ile **aynı hedefi** optimize eder ama **doğrudan RL kullanmaz**.
- Bunun yerine **sadece supervised learning** (tercih çiftleri üzerinde bir sınıflandırma loss'u) kullanır; ayrı bir reward model eğitmeye ya da eğitim sırasında modelden sample almaya gerek yok.
- **Daha basit eğitim süreci**; makaleye göre performansı PPO tabanlı RLHF'ye eşit veya daha iyi.
- Bu şaşırtıcı olmayabilir: RLHF de LLM'in ürettiği çıktıları ve bunlara dair insan geri bildirimini kullanıyor — tercih verisinin ötesinde yeni bir bilgi eklemiyor; DPO bu bilgiyi doğrudan loss'a koyuyor.
- **Hâlâ yeni! — 2023.**

![RLHF ile DPO karşılaştırması: RLHF tercih verisinden önce reward model'i maximum likelihood ile eğitip sonra LM policy'yi reinforcement learning ile güncelliyor; DPO aynı tercih verisinden doğrudan maximum likelihood ile son LM'i eğitiyor.](../../../NLP/fig/nlpB_paper_rafailov2023_fig1.png)

> Figür: Rafailov et al. (2023), *Direct Preference Optimization: Your Language Model is Secretly a Reward Model*, Figure 1 — [arXiv:2305.18290](https://arxiv.org/abs/2305.18290)

- Figürde soldaki kutuda iki ayrı model (reward model + LM policy) ve aralarında "sample completions / label rewards" döngüsü var; sağdaki DPO kutusunda bu döngü tamamen yok — tercih çifti ($y_w \succ y_l$, bizim notasyonda $y^+ \succ y^-$) doğrudan son LM'in loss'una giriyor.

$$
\mathcal{L}_{\mathrm{DPO}}(\theta) = -\mathbb{E}_{(x, y^{+}, y^{-})}\left[\log \sigma\left(\beta\left(\log\frac{\pi_{\theta}(y^{+} \mid x)}{\pi_{\mathrm{ref}}(y^{+} \mid x)} - \log \frac{\pi_{\theta}(y^{-} \mid x)}{\pi_{\mathrm{ref}}(y^{-} \mid x)}\right)\right)\right]
$$

- $x$: prompt; $y^+$: tercih edilen cevap; $y^-$: tercih edilmeyen cevap; $\pi_\theta$: eğitilen model (policy); $\pi_{\mathrm{ref}}$: referans model (genelde SFT modeli, dondurulmuş); $\sigma$: sigmoid; $\beta > 0$: tercih sinyalinin gücünü (ve referanstan ne kadar uzaklaşılabileceğini) ayarlayan hiperparametre.
- Sezgi: tercih edilen cevabın olasılığını referansa göre **artır**, tercih edilmeyeninkini **azalt** — bu bir **logistic regression** (Bradley–Terry modeli).

TRL ile DPO (UltraFeedback tercih veri seti):

```python
from trl import DPOTrainer
from datasets import load_dataset

trainer = DPOTrainer(
    model="Qwen/Qwen3-0.6B",
    train_dataset=load_dataset("trl-lib/ultrafeedback_binarized", split="train"),
)
trainer.train()
```

> Kaynak: [DPO Trainer — TRL docs](https://huggingface.co/docs/trl/dpo_trainer) — [huggingface/trl, docs/source/dpo_trainer.md, L19-L28](https://github.com/huggingface/trl/blob/f2b8353877d827aee5d71348a8fd0ab64095db51/docs/source/dpo_trainer.md#L19-L28)

- Veri setinin her satırında `prompt`, `chosen` ($y^+$) ve `rejected` ($y^-$) alanları var. Tipik pipeline: **pretraining → SFT (`SFTTrainer`) → DPO (`DPOTrainer`)**.

### Learning goals (Week 12) — revisited

1. LLM'lerin nasıl çalıştığını anlat → decoder-only next-word prediction, sampling.
2. Causal ve bidirectional LM'leri açıkla → GPT vs BERT.
3. Pretraining ve finetuning'in nasıl çalıştığını anla → self-supervised CE loss; 4 finetuning türü.
4. LLM'lerin potansiyel zararlarını tartış → hallucination, copyright, privacy, toxicity, misinformation.
5. Model alignment ve prompting'i öğren → prompt templates, few-shot, CoT, SFT, RLHF/DPO.

### Sık yapılan hatalar / sınav tuzakları

- **BERT encoder-only ve bidirectional**; metin üretimi için doğal değil. **GPT decoder-only ve causal.**
- MLM'de loss **sadece maskelenmiş pozisyonlarda** hesaplanır.
- Word2Vec de iki yönlü pencere kullanır ama **static**'tir; "bidirectional" tek başına contextual demek değil.
- **Few-shot prompting ağırlıkları güncellemez** (in-context learning); finetuning günceller.
- Instruction tuning = **SFT**; RLHF/DPO = **preference alignment**. Sıra genelde pretraining → SFT → preference alignment.
- RLHF'de RL, **reward model**'in skorunu maksimize eder; reward model insan tercihlerinden öğrenilir. DPO'da ayrı reward model ve RL döngüsü yok.
- Perplexity BERT gibi MLM'ler için iyi tanımlı değil (önceki parça).

### Endüstride

- **Encoder'lar** (BERT, RoBERTa, DeBERTa, ModernBERT) hâlâ sınıflandırma, NER, arama/retrieval embedding'leri (sentence-transformers, bi-/cross-encoder reranker'lar) için en verimli seçenek — ucuz ve hızlı.
- **Prompt engineering** pratikte: system prompt'lar, template'ler, few-shot örneklerin retrieval ile seçilmesi, structured output (JSON schema); DSPy gibi araçlar **automatic prompt optimization** yapıyor.
- **Alignment pipeline'ı:** açık modellerde SFT + DPO (TRL, Axolotl, LLaMA-Factory); tercih verisi için insan etiketleme veya LLM-as-a-judge (RLAIF).
- Chain-of-thought, "reasoning" modellerinde eğitim sürecinin bir parçası hâline geldi.

### Pratik

- **Soru:** Causal ve bidirectional LM'ler arasındaki fark nedir; hangisi NER için daha uygun?
    - **Cevap:** Causal sadece sol bağlamı görür ve üretim için; bidirectional her iki tarafı görür, temsil kalitesi daha iyi → NER için bidirectional (BERT).
- **Soru:** Sentiment için zero-shot ve 2-shot bir prompt yaz.
    - **Cevap:** Zero-shot: `{input}; Overall, it was` ya da restricted template; 2-shot: yukarıdaki örnek.
- **Soru:** RLHF ile DPO'nun farkı?
    - **Cevap:** RLHF: tercihlerden reward model + RL (PPO); DPO: aynı tercih verisiyle doğrudan supervised (sigmoid) loss, reward model ve RL yok.
- **Soru:** Instruction-tuned bir modeli görülmemiş görevlerde nasıl değerlendirirsin?
    - **Cevap:** Görevleri benzerlik kümelerine ayırıp **küme bazında leave-one-out**.

### Kaynaklar

- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. NAACL. [ACL Anthology N19-1423](https://aclanthology.org/N19-1423/), [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)
- Coenen, A. et al. (2019). Visualizing and Measuring the Geometry of BERT. NeurIPS. [arXiv:1906.02715](https://arxiv.org/abs/1906.02715)
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 8 "Post-training" ve Chapter 9 "Masked Language Models". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/)
- Brown, T. et al. (2020). Language Models are Few-Shot Learners. NeurIPS. [arXiv:2005.14165](https://arxiv.org/abs/2005.14165)
- Min, S. et al. (2022). Rethinking the Role of Demonstrations: What Makes In-Context Learning Work? EMNLP. [arXiv:2202.12837](https://arxiv.org/abs/2202.12837)
- Wei, J. et al. (2022). Finetuned Language Models Are Zero-Shot Learners (FLAN). ICLR. [arXiv:2109.01652](https://arxiv.org/abs/2109.01652)
- Mishra, S., Khashabi, D., Baral, C., & Hajishirzi, H. (2022). Cross-Task Generalization via Natural Language Crowdsourcing Instructions. ACL. [arXiv:2104.08773](https://arxiv.org/abs/2104.08773)
- Wei, J. et al. (2022). Chain-of-Thought Prompting Elicits Reasoning in Large Language Models. NeurIPS. [arXiv:2201.11903](https://arxiv.org/abs/2201.11903)
- Zhou, Y. et al. (2023). Large Language Models Are Human-Level Prompt Engineers. ICLR. [arXiv:2211.01910](https://arxiv.org/abs/2211.01910)
- Christiano, P. et al. (2017). Deep Reinforcement Learning from Human Preferences. NeurIPS. [arXiv:1706.03741](https://arxiv.org/abs/1706.03741)
- Ouyang, L. et al. (2022). Training language models to follow instructions with human feedback. NeurIPS. [arXiv:2203.02155](https://arxiv.org/abs/2203.02155)
- Rafailov, R. et al. (2023). Direct Preference Optimization: Your Language Model is Secretly a Reward Model. NeurIPS. [arXiv:2305.18290](https://arxiv.org/abs/2305.18290)
- Hugging Face docs: [Masked language modeling](https://huggingface.co/docs/transformers/tasks/masked_language_modeling), [TRL DPO Trainer](https://huggingface.co/docs/trl/dpo_trainer)
