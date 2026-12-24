---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 11 — Fine-Tuning LLMs: SFT, PEFT/LoRA ve Alignment"
language: tr
source: LLM/11_fine_tuning_peft_alignment.md
covers:
  - "Modern LLM eğitiminin üç aşaması: Pretraining (base) → SFT (instruct) → Preference tuning (aligned)"
  - "SFT: aynı loss, farklı veri; label masking (`-100`), LIMA hipotezi, chat template eşleşmesi"
  - "Memory accounting ve PEFT: LoRA ($W + BA$), QLoRA (NF4 + BF16 adaptör)"
  - "Alignment ailesi: RLHF (PPO), DPO, GRPO — formüller ve TRL kodları"
  - "Encoder (BERT) fine-tuning stratejileri; Araya Pratik 10"
sections:
  - {line: 38, title: "11.1 Modern LLM eğitiminin üç aşaması (sequential pipeline)"}
  - {line: 49, title: "11.2 SFT (Supervised Fine-Tuning) mekanizması ve veri kalitesi"}
  - {line: 113, title: "11.3 Memory accounting: neden full fine-tuning pahalı?"}
  - {line: 134, title: "11.4 PEFT ve LoRA (Low-Rank Adaptation) mekanizması"}
  - {line: 233, title: "11.5 Alignment ve preference tuning (RLHF, DPO, GRPO)"}
  - {line: 325, title: "11.6 Encoder (BERT) fine-tuning stratejileri"}
  - {line: 350, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 361, title: "Endüstride"}
  - {line: 367, title: "Pratik"}
  - {line: 463, title: "Kaynaklar"}
---

## Ünite 11 — Fine-Tuning LLMs: SFT, PEFT/LoRA ve Alignment

**Bu bölümde:**

- Modern LLM eğitiminin üç aşaması: Pretraining (base) → SFT (instruct) → Preference tuning (aligned)
- SFT: aynı loss, farklı veri; label masking (`-100`), LIMA hipotezi, chat template eşleşmesi
- Memory accounting ve PEFT: LoRA ($W + BA$), QLoRA (NF4 + BF16 adaptör)
- Alignment ailesi: RLHF (PPO), DPO, GRPO — formüller ve TRL kodları
- Encoder (BERT) fine-tuning stratejileri; Araya Pratik 10

Fine-tuning süreci, bir modelin ham bir **"Internet simülatörü"**nden (base model) profesyonel bir **"Asistan"**a veya **"Düşünür"**e (reasoning model) dönüşme hikâyesidir. Sınavda özellikle **memory accounting**, **loss masking** ve **LoRA mekanizması** üzerinden gelebilecek teknik soruları yakalamak için *3 — Fine-tuning LLMs.pdf* ve ilgili ders notlarını en ince ayrıntısına kadar maddeleştirdim.

### 11.1 Modern LLM eğitiminin üç aşaması (sequential pipeline)

| Aşama | Çıktı | Veri | Ne öğrenilir |
|---|---|---|---|
| **Stage 1: Pretraining** | Base model | Devasa ham metin (Llama 3: 15T+ token), next-token prediction | Dil ve dünya bilgisi; ama talimat izleyemez |
| **Stage 2: SFT** | Instruct model | Seçilmiş, çoğunlukla insan eliyle yazılmış soru–cevap çiftleri | "Asistan" personası, **interface** |
| **Stage 3: Preference tuning** | Aligned model | Tercih çiftleri (iyi vs kötü cevap) veya doğrulanabilir ödüller | Modelin **"tadı" (taste)**: güvenlik, doğruluk, kısalık/uzunluk gibi insan tercihleri (RLHF, DPO, GRPO) |

- Base model soruyu cevaplamak yerine **yeni sorular sormaya devam eder**: çünkü internette bir soru listesinin devamı genelde başka bir sorudur. Bunu şöyle düşün: base model "internet simülatörü"dür; ne görürse onun devamını simüle eder.
- Ünite 6'daki (Karpathy) pipeline ile aynı resim: pretraining bilgi kazandırır, sonraki aşamalar davranışı şekillendirir.

### 11.2 SFT (Supervised Fine-Tuning) mekanizması ve veri kalitesi

- **Aynı loss fonksiyonu, farklı veri:** Algoritmik olarak pretraining ile aynıdır — token-level **cross-entropy** (next-token NLL). Fark, verinin yapılandırılmış (prompt → cevap) olmasıdır:

$$
\mathcal{L}_{\text{SFT}}(\theta) = -\sum_{t \in \mathcal{A}} \log p_\theta(y_t \mid y_{<t})
$$

- $y_t$: $t$. hedef token; $y_{<t}$: önceki tüm token'lar (prompt dahil); $\mathcal{A}$: loss'a katılan pozisyonlar — SFT'de sadece **asistan cevabının** token'ları.

- **Label masking (sentinel `-100`):** SFT'de loss sadece asistanın verdiği cevap token'ları üzerinden hesaplanır. Kullanıcı prompt'u ve system mesajı token'larının label'ı **`-100`** (PyTorch `CrossEntropyLoss`'un varsayılan `ignore_index`'i) yapılır. Bu, modelin **kullanıcı gibi soru sormayı değil, sadece cevap vermeyi** öğrenmesini sağlar.
  - Prompt token'ları yine **input** olarak modele girer (bağlam olarak gerekli); sadece **label**'ları maskelenir.

```python
# Kavram: input_ids aynı kalır, sadece labels maskelenir
input_ids = prompt_ids + answer_ids
labels    = [-100] * len(prompt_ids) + answer_ids   # prompt loss'a girmez
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

TRL'de bu tek bir bayraktır:

```python
training_args = SFTConfig(assistant_only_loss=True)
```

> Kaynak: [TRL — SFT Trainer, "Train on assistant messages only"](https://github.com/huggingface/trl/blob/f2b8353877d827aee5d71348a8fd0ab64095db51/docs/source/sft_trainer.md#L164-L176) — `docs/source/sft_trainer.md`. Doküman: loss "only on the assistant responses, ignoring user or system messages"; prompt-completion formatında `completion_only_loss` varsayılan olarak açıktır.

- **LIMA hipotezi (Less Is More for Alignment):** SFT'de **miktar değil kalite** kritiktir. Zhou et al. (2023), sadece **1.000** özenle seçilmiş örnekle eğitilen 65B LLaMA'nın, çok daha büyük instruction setleriyle eğitilmiş modellerle rekabet ettiğini gösterdi. **Superficial alignment hypothesis:** bilgi pretraining'de kazanılır; SFT sadece bu bilginin **nasıl sunulacağını** (format/üslup) öğretir.
- **Chat templates (`<|im_start|>` / `<|im_end|>`):** Modelin **ne zaman susacağını** (end-of-turn) ve kimin konuştuğunu öğrenmesi için ChatML veya Llama-3 formatı gibi özel şablonlar kullanılır. Eğitimde kullanılan şablon ile inference'ta kullanılan şablonun **birebir eşleşmesi zorunludur**; aksi hâlde model **gibberish** üretir, rolleri karıştırır veya durmadan konuşur.

```python
tokenized_chat = tokenizer.apply_chat_template(messages, tokenize=False,
                                               add_generation_prompt=True)
```

```text
<|im_start|>user
Hi there!<|im_end|>
<|im_start|>assistant
Nice to meet you!<|im_end|>
<|im_start|>user
Can I ask a question?<|im_end|>
<|im_start|>assistant
```

> Kaynak: [Transformers — Chat templates, `add_generation_prompt`](https://github.com/huggingface/transformers/blob/5e504a35c65b6116a4fc0e63597f186efa1b12ab/docs/source/en/chat_templating.md#L129-L165) — `docs/source/en/chat_templating.md` (satır bölündü; çıktı `add_generation_prompt=True` hâli). `add_generation_prompt=True`, sona asistan cevabının başladığını gösteren token'ları ekler; yoksa model kullanıcının mesajını **devam ettirebilir**.

TRL ile en kısa SFT:

```python
from trl import SFTTrainer
from datasets import load_dataset

trainer = SFTTrainer(
    model="Qwen/Qwen3-0.6B",
    train_dataset=load_dataset("trl-lib/Capybara", split="train"),
)
trainer.train()
```

> Kaynak: [TRL — SFT Trainer, Quick start](https://github.com/huggingface/trl/blob/f2b8353877d827aee5d71348a8fd0ab64095db51/docs/source/sft_trainer.md#L13-L27) — `docs/source/sft_trainer.md`

### 11.3 Memory accounting: neden full fine-tuning pahalı?

- **Bellek darboğazı:** 8B parametreli bir modeli tam eğitmek (**full fine-tuning**), Adam optimizer state ve gradyanlar dahil **~100 GB ve üzeri** VRAM gerektirir (aktivasyonlar hariç).
- Parametre başına byte hesabı (mixed precision + Adam):

| Bileşen | Byte / parametre |
|---|---|
| BF16 ağırlık | 2 |
| BF16 gradyan | 2 |
| Adam $m$ (FP32) | 4 |
| Adam $v$ (FP32) | 4 |
| FP32 master ağırlık (tipik mixed precision) | 4 |
| **Toplam** | **12–16** |

$$
\text{Bellek} \approx N_{params} \times 16 \text{ byte} = 8 \times 10^9 \times 16 \approx 128 \text{ GB}
$$

- Master kopya tutulmazsa $\approx 12$ byte → ~96 GB. Notumdaki "80–100 GB" bu alt sınıra karşılık gelir; üzerine **aktivasyonlar** (batch × seq_len ile büyür) eklenir.
- Inference'ta ise sadece ağırlıklar: $8 \times 10^9 \times 2 = 16$ GB (+ KV cache, Ünite 10).

### 11.4 PEFT ve LoRA (Low-Rank Adaptation) mekanizması

- **Low-rank hypothesis:** Modelin milyarlarca parametresi olsa da, belirli bir göreve adaptasyon için gereken ağırlık değişimi $\Delta W$ aslında çok düşük bir **"intrinsic rank"** içindedir (Hu et al., 2021; Aghajanyan et al., 2020).
- **Mekanizma ($W + BA$):** Orijinal ağırlık matrisi $W_0$ **dondurulur (freeze)**. Yanına iki küçük matris eklenir:

$$
h = W_0 x + \Delta W x = W_0 x + \frac{\alpha}{r} B A x, \quad B \in \mathbb{R}^{d \times r},\ A \in \mathbb{R}^{r \times k},\ r \ll \min(d, k)
$$

- $W_0 \in \mathbb{R}^{d \times k}$: donmuş pretrained ağırlık; $A$: rastgele başlatılır, $B$: **sıfır** başlatılır → eğitimin başında $\Delta W = 0$, model tam olarak base model gibi davranır; $r$: rank (genellikle **8 veya 16**); $\alpha$ (`lora_alpha`): ölçek, güncelleme $\frac{\alpha}{r}$ ile çarpılır.

LoRA paper'ının ilk sayfasındaki figür formülün birebir çizimi: $x$ hem donmuş pretrained ağırlıktan (mavi) hem de $A$ ($d \to r$, Gauss başlatma) ve $B$ ($r \to d$, sıfır başlatma) darboğazından (turuncu) geçer; iki çıktı toplanıp $h$ olur. Eğitilen tek şey turuncu kısımdır.

![LoRA reparametrizasyonu: donmuş W (d × d) yanında rank-r'lik A (N(0, σ²) başlatma) ve B (0 başlatma); çıktılar toplanarak h elde edilir. Sadece A ve B eğitilir.](../../../LLM/fig/paper_hu2021_fig1.png)

> Figür: Hu et al. (2021), *LoRA: Low-Rank Adaptation of Large Language Models*, Figure 1 — [arXiv:2106.09685](https://arxiv.org/abs/2106.09685)

- **Parametre tasarrufu (bir matris için):** $d = k = 4096$, $r = 8$:

$$
\frac{d \cdot k}{r(d + k)} = \frac{4096^2}{8 \times 8192} = \frac{16{,}777{,}216}{65{,}536} = 256
$$

  Yani tek bir matriste eğitilecek parametre **~250 kat** azalır. Tüm model ölçeğinde (sadece seçilen projeksiyonlara LoRA konduğu için) oran çok daha büyüktür: LoRA paper'ı GPT-3 175B için eğitilecek parametrede **10.000 kat**, GPU belleğinde **3 kat** azalma raporlar.
- **Inference'ta ek gecikme yok:** Eğitimden sonra $W = W_0 + \frac{\alpha}{r} BA$ birleştirilir (**merge**); adapter'lar ayrıca tutulup göreve göre değiştirilebilir de (bir base + çok adapter).

Orijinal LoRA implementasyonu (Microsoft `loralib`) — forward'da tam olarak yukarıdaki formül:

```python
        if r > 0:
            self.lora_A = nn.Parameter(self.weight.new_zeros((r, in_features)))
            self.lora_B = nn.Parameter(self.weight.new_zeros((out_features, r)))
            self.scaling = self.lora_alpha / self.r
            # Freezing the pre-trained weight matrix
            self.weight.requires_grad = False
    # ...
    def forward(self, x: torch.Tensor):
        def T(w):
            return w.transpose(0, 1) if self.fan_in_fan_out else w
        if self.r > 0 and not self.merged:
            result = F.linear(x, T(self.weight), bias=self.bias)
            result += (self.lora_dropout(x) @ self.lora_A.transpose(0, 1)
                       @ self.lora_B.transpose(0, 1)) * self.scaling
            return result
        else:
            return F.linear(x, T(self.weight), bias=self.bias)
```

> Kaynak: [microsoft/LoRA — loralib/layers.py, `class Linear`](https://github.com/microsoft/LoRA/blob/c4593f060e6a368d7bb5af5273b8e42810cdef90/loralib/layers.py#L109-L151) — satır 109–114 ve 144–151 (uzun satır 100 karakter için bölündü). Init yorumu repo'da: A kaiming-uniform, B sıfır.

Endüstride ise Hugging Face **PEFT** kullanılır:

```python
from peft import LoraConfig, TaskType

peft_config = LoraConfig(target_modules=["q_proj"], task_type=TaskType.CAUSAL_LM,
                         inference_mode=False, r=8, lora_alpha=32, lora_dropout=0.1)
```

```python
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-1B")
```

```python
from peft import get_peft_model, LoraConfig

peft_config = LoraConfig()  # or your other PEFT method of choice
peft_model = get_peft_model(model, peft_config)
peft_model.print_healthcheck()
```

> Kaynak: [PEFT — Quicktour](https://github.com/huggingface/peft/blob/f65931fd144f37ceb796831e6acefd99402a32bb/docs/source/quicktour.md#L44-L94) — `docs/source/quicktour.md` (ilk blok satır bölündü). Doküman: `q_proj` verildiğinde PEFT tüm `model.layers[:].self_attn.q_proj` katmanlarını **suffix eşleşmesiyle** hedefler; sarma işlemi base modeli **in-place** değiştirir. Eğitilebilir parametre sayısı için klasik çağrı `model.print_trainable_parameters()`.

- **QLoRA (4-bit fine-tuning):** Base modeli **4-bit NF4** olarak dondurup, gradyanları **BF16 LoRA adaptörleri** üzerinden akıtır. Ek hileler: **double quantization** (quantization sabitlerini de quantize eder, ~0.4 bit/parametre tasarruf) ve **paged optimizers** (bellek tepelerinde optimizer state'i CPU'ya sayfalar). Dettmers et al. (2023) **65B** modeli tek **48 GB** GPU'da fine-tune etti; bugün 70B sınıfı modeller tek bir 48–80 GB GPU'da QLoRA ile eğitilebiliyor.

QLoRA paper'ı üç yöntemi bellek açısından karşılaştırır: full fine-tuning'de 16-bit modelin tüm ağırlıkları için 32-bit optimizer state tutulur; LoRA'da base 16-bit kalır, optimizer state sadece küçük adaptörler için tutulur; QLoRA'da base 4-bit'e (NF4) iner, gradyan 4-bit model üzerinden BF16 adaptörlere akar ve optimizer state bellek tepelerinde CPU'ya sayfalanır (paging flow).

![Full finetuning, LoRA ve QLoRA'nın bellek gereksinimleri: base model (16-bit / 16-bit / 4-bit), 16-bit adaptörler, 32-bit optimizer state; QLoRA'da paged optimizer ile CPU'ya sayfalama.](../../../LLM/fig/paper_dettmers2023_fig1.png)

> Figür: Dettmers et al. (2023), *QLoRA: Efficient Finetuning of Quantized LLMs*, Figure 1 — [arXiv:2305.14314](https://arxiv.org/abs/2305.14314)

QLoRA'nın resmî reposunda model yükleme:

```python
        quantization_config=BitsAndBytesConfig(
            load_in_4bit=args.bits == 4,
            load_in_8bit=args.bits == 8,
            llm_int8_threshold=6.0,
            llm_int8_has_fp16_weight=False,
            bnb_4bit_compute_dtype=compute_dtype,
            bnb_4bit_use_double_quant=args.double_quant,
            bnb_4bit_quant_type=args.quant_type,
        ),
```

> Kaynak: [artidoro/qlora — qlora.py](https://github.com/artidoro/qlora/blob/7f4e95a68dc076bea9b3a413d2b512eca6d004e5/qlora.py#L318-L326) — satır 318–326 (`AutoModelForCausalLM.from_pretrained` çağrısının içi; varsayılan `quant_type` = `nf4`)

### 11.5 Alignment ve preference tuning (RLHF, DPO, GRPO)

- **Preference pairs ($y_w, y_l$):** Model "doğru cevabı" taklit etmekten ziyade, **iyi cevap** ($y_w$, winner / chosen) ile **kötü cevap** ($y_l$, loser / rejected) arasındaki **farkı** öğrenir. Veri tipik olarak `(prompt, chosen, rejected)` üçlüsüdür.

#### RLHF (orijinal tarif)

- Adımlar (Ouyang et al., 2022 — InstructGPT): SFT → insan tercihleriyle **reward model** eğitimi → **PPO** ile policy optimizasyonu (reward'u maksimize et, KL cezasıyla referanstan çok uzaklaşma).

InstructGPT paper'ının ünlü üç adım diyagramı: Step 1'de etiketleyici örnek cevabı yazar ve GPT-3 bununla SFT'lenir; Step 2'de aynı prompt'a üretilen birkaç cevabı etiketleyici en iyiden en kötüye sıralar (D > C > A = B) ve bu sıralamalarla reward model (RM) eğitilir; Step 3'te policy yeni prompt'a cevap üretir, RM bir ödül $r_k$ verir ve PPO policy'yi bu ödülle günceller (döngü).

![InstructGPT'nin üç adımı: (1) demonstration verisiyle supervised policy (SFT), (2) karşılaştırma verisiyle reward model, (3) reward model'e karşı PPO ile policy optimizasyonu.](../../../LLM/fig/paper_ouyang2022_fig2.png)

> Figür: Ouyang et al. (2022), *Training language models to follow instructions with human feedback*, Figure 2 — [arXiv:2203.02155](https://arxiv.org/abs/2203.02155)

- PPO tabanlı RLHF bellekte aynı anda **dört model** gerektirir: **policy** (eğitilen), **reference** (KL için donmuş SFT), **reward model** ve **value model (critic)**. Hiperparametreye çok duyarlı, karmaşık ve **reward hacking** riskine açıktır (model, reward model'in açıklarını sömürür: ör. gereksiz uzun cevaplar).

#### DPO (Direct Preference Optimization)

- **Ayrı bir reward modeline ve RL döngüsüne ihtiyaç duymaz.** Modelin kendi olasılık dağılımını kullanarak iyi cevabı yukarı, kötü cevabı aşağı iter; sadece bir **reference** model (donmuş SFT kopyası) gerekir. Matematiksel olarak daha stabil ve verimlidir (Rafailov et al., 2023).

Farkı DPO paper'ının ilk figürü tek bakışta gösterir: RLHF'de tercih verisinden önce maximum likelihood ile bir reward model eğitilir, sonra LM policy bu RM'den örnekleyip RL ile güncellenir (iki aşama, döngü). DPO'da aynı tercih verisi ($y_w \succ y_l$) doğrudan son LM'e maximum likelihood benzeri bir loss ile uygulanır; arada RM ve RL döngüsü yoktur.

![Sol: RLHF, tercih verisi → reward model → RL döngüsüyle LM policy. Sağ: DPO, tercih verisi → doğrudan maximum likelihood ile final LM.](../../../LLM/fig/paper_rafailov2023_fig1.png)

> Figür: Rafailov et al. (2023), *Direct Preference Optimization: Your Language Model is Secretly a Reward Model*, Figure 1 — [arXiv:2305.18290](https://arxiv.org/abs/2305.18290)

DPO loss'u:

$$
\mathcal{L}_{\mathrm{DPO}}(\theta) = -\mathbb{E}_{(x, y_w, y_l)}\left[\log \sigma\left(\beta \left(\log \frac{\pi_\theta(y_w \mid x)}{\pi_{\mathrm{ref}}(y_w \mid x)} - \log \frac{\pi_\theta(y_l \mid x)}{\pi_{\mathrm{ref}}(y_l \mid x)}\right)\right)\right]
$$

- $x$: prompt; $\pi_\theta$: eğitilen policy; $\pi_{\mathrm{ref}}$: referans model; $\sigma$: sigmoid; $\beta > 0$: tercih sinyalinin gücü / referanstan ne kadar uzaklaşılabileceği.
- Sezgi: parantez içi, "implicit reward" farkıdır; loss bir **Bradley-Terry** lojistik regresyonu gibi çalışır. TRL dokümanının notu: pratikte bu genelde kötü cevabın olasılığını **bastırarak** olur, iyi cevabınkini artırarak değil.

```python
from trl import DPOTrainer
from datasets import load_dataset

trainer = DPOTrainer(
    model="Qwen/Qwen3-0.6B",
    train_dataset=load_dataset("trl-lib/ultrafeedback_binarized", split="train"),
)
trainer.train()
```

> Kaynak: [TRL — DPO Trainer, Quick start](https://github.com/huggingface/trl/blob/f2b8353877d827aee5d71348a8fd0ab64095db51/docs/source/dpo_trainer.md#L15-L29) — `docs/source/dpo_trainer.md`. Veri: her örnekte `prompt`, `chosen`, `rejected`.

#### GRPO (Group Relative Policy Optimization)

- **DeepSeek-R1'in arkasındaki güç** (algoritma DeepSeekMath paper'ında tanıtıldı; Shao et al., 2024). Ayrı bir **critic (value) modeline gerek duymaz**: aynı prompt için $G$ cevap üretir ve her cevabın avantajını **grup ortalamasına göre** hesaplar:

$$
\hat{A}_{i} = \frac{r_i - \text{mean}(r_1, \dots, r_G)}{\text{std}(r_1, \dots, r_G)}
$$

- $r_i$: $i$. cevabın ödülü (ör. matematik cevabı doğru mu, kod testleri geçti mi); grubun ortalamasından iyi olan cevaplar güçlendirilir, kötüler zayıflatılır. Loss, PPO'nun clipped objective'ine benzer, isteğe bağlı KL cezasıyla.

PPO ile GRPO'yu yan yana koyan figür: üstte PPO'da tek çıktı $o$ için reward model ödülü ve **value model** (eğitilen, sarı) tahmini GAE'ye girer, avantaj $A$ böyle hesaplanır. Altta GRPO aynı soru $q$ için $G$ çıktı $o_1 \dots o_G$ üretir, ödülleri $r_1 \dots r_G$ "group computation" ile normalize edip avantajları $A_1 \dots A_G$ verir; value model tamamen ortadan kalkar, KL de reward'a eklenmek yerine doğrudan loss'a girer.

![Üstte PPO: policy, reference, reward ve value modelleri, GAE ile avantaj. Altta GRPO: grup hâlinde G çıktı, ödüllerin grup içi normalizasyonu ile avantaj; value model yok. Sarı: eğitilen, mavi: donmuş modeller.](../../../LLM/fig/paper_shao2024_fig4.png)

> Figür: Shao et al. (2024), *DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models*, Figure 4 — [arXiv:2402.03300](https://arxiv.org/abs/2402.03300)

- Matematik/kod gibi **doğrulanabilir (verifiable)** ödüllü alanlarda (RLVR) muazzam bir **reasoning** yeteneği geliştirir: model uzun "düşünme izleri" üretmeyi kendisi keşfeder (Ünite 9.10).

```python
# train_grpo.py
from datasets import load_dataset
from trl import GRPOTrainer
from trl.rewards import accuracy_reward

dataset = load_dataset("trl-lib/DeepMath-103K", split="train")

trainer = GRPOTrainer(
    model="Qwen/Qwen2.5-0.5B-Instruct",
    reward_funcs=accuracy_reward,
    train_dataset=dataset,
)
trainer.train()
```

> Kaynak: [TRL — GRPO Trainer, Quick start](https://github.com/huggingface/trl/blob/f2b8353877d827aee5d71348a8fd0ab64095db51/docs/source/grpo_trainer.md#L29-L44) — `docs/source/grpo_trainer.md`. Doküman notu: TRL'de varsayılan `beta = 0.0` (KL terimi kapalı), son çalışmalar KL'nin GRPO için şart olmadığını gösterdiği için.

| | RLHF (PPO) | DPO | GRPO |
|---|---|---|---|
| Reward model | Var (öğrenilmiş) | Yok (implicit) | Ödül fonksiyonu / verifier (veya RM) |
| Critic / value model | Var | Yok | Yok (grup ortalaması baseline) |
| Online üretim | Evet | Hayır (offline çiftler) | Evet ($G$ cevap / prompt) |
| Bellekteki modeller | Policy, ref, RM, critic | Policy, ref | Policy, (ref) |
| Güçlü yanı | Esnek, genel | Basit, stabil | Reasoning, doğrulanabilir görevler |

### 11.6 Encoder (BERT) fine-tuning stratejileri

- **Task heads:** BERT'in üzerine küçük bir lineer katman eklenerek sınıflandırma, NER (token classification) veya QA (span start/end) için eğitilir (Ünite 4).
- **Freezing layers:** Alt katmanlar genel dil özelliklerini (morfoloji, sözdizimi) sakladığı için dondurulabilir. Sadece **üst 4–6 katmanı** eğitmek, performanstan pek ödün vermeden çok daha hızlı yakınsama sağlar.

```python
from transformers import AutoModelForSequenceClassification

model = AutoModelForSequenceClassification.from_pretrained(
    "google-bert/bert-base-uncased", num_labels=2)
for p in model.bert.embeddings.parameters():
    p.requires_grad = False
for layer in model.bert.encoder.layer[:8]:   # alt 8 katman donar, üst 4 eğitilir
    for p in layer.parameters():
        p.requires_grad = False
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

- **BERT vs generative LLM:** Görev sadece metni **anlamak** ise (sınıflandırma, duygu analizi, NER), BERT hâlâ daha **hızlı, ucuz ve stabildir**.

**Sokratik tasarım sorgulaması:** Ders notlarında (Slide 16, *Fine-Tuning BERT*) alt katmanları dondurmanın performans üzerinde minimal etkisi olduğunu gördük. Pretraining'de **NSP (Next Sentence Prediction)** için kullanılan **Pooler layer** (Slide 68), sınıflandırma görevlerinde genellikle **mean pooling** ile değiştiriliyor. Neden NSP için optimize edilmiş bu pooler'ı downstream görevlerde (ör. duygu analizi) kullanmak mean pooling'e göre daha düşük performans verebilir? Pooler'daki **Tanh** aktivasyonunun nasıl bir sınırlayıcı rolü olabilir? (İpucu: gradyan akışı ve tüm token temsillerinin ortalamasını almanın bilgi zenginliği.)

- Kısa cevap: Pooler ağırlıkları NSP'nin "bu iki cümle ardışık mı?" sorusuna göre şekillendi; bu, duygu gibi başka bir göreve uygun bir özet değildir. Tek bir `[CLS]` vektörüne bağlı kalmak bilgiyi tek noktada sıkıştırır; mean pooling tüm token'lardan bilgi toplar. Tanh çıktıyı $[-1, 1]$'e sıkıştırır ve doygun bölgede türevi ($1 - \tanh^2$) sıfıra yaklaştığı için gradyan akışını zayıflatabilir.

### Sık yapılan hatalar / sınav tuzakları

- SFT'de prompt token'larını **input'tan** çıkarmak: hayır — sadece **label**'ları `-100` olur.
- `-100` yerine `0` ile maskelemek: `0` geçerli bir token id'sidir, loss'a girer.
- Eğitim ve inference chat template'lerini farklı kullanmak → gibberish / durmayan üretim.
- LoRA'da $B$'yi de rastgele başlatmak: $\Delta W \neq 0$ olur, eğitim başında model bozulur. Biri (genelde $B$) sıfır.
- `target_modules=[]` vermek: LoRA hiçbir katmana uygulanmaz (Pratik 10-C).
- "DPO'da referans model yok" demek: **reward model** yok, **referans model** var.
- RLHF'yi "üç model" sanmak: PPO'da critic ile birlikte dört.
- "QLoRA ile eğitilen adaptör 4-bit'tir" demek: base 4-bit (NF4) donmuş, **adaptörler BF16**.

### Endüstride

- Stack: Hugging Face **TRL** (`SFTTrainer`, `DPOTrainer`, `GRPOTrainer`) + **PEFT** (LoRA/QLoRA) + **bitsandbytes**; hızlı tek-GPU için Unsloth, çoklu GPU için DeepSpeed ZeRO / FSDP; config tabanlı Axolotl, LLaMA-Factory.
- Tipik kurumsal akış: açık bir instruct model → domain verisiyle QLoRA SFT → (gerekirse) DPO ile üslup/güvenlik → eval (Ünite 12) → adaptörü merge edip vLLM ile servis (vLLM çoklu LoRA adaptörünü aynı anda sunabilir).
- Veri kalitesi (LIMA) genelde hiperparametreden daha belirleyicidir: deduplication, temiz format, doğru chat template.

### Pratik

#### Araya Pratik 10: Fine-Tuning, PEFT, LoRA ve Alignment

**10-A — Kısa Hatırlatma**

- SFT instruction-response verisiyle supervised adaptasyon yapar.
- LoRA düşük rank adaptör eğitir; ana ağırlıklar çoğu zaman donar.
- DPO/RLHF/GRPO preference alignment ailesindedir.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | Base model seçilir | [U10-P1: ______] |
| 2 | SFT dataset hazırlanır | [U10-P2: ______] |
| 3 | LoRA adapter eklenir | [U10-P3: ______] |
| 4 | Preference tuning yapılır | [U10-P4: ______] |
| 5 | Eval ve safety kontrolü | [U10-P5: ______] |

Cevap Anahtarı: P1=base model; P2=instruction data; P3=LoRA; P4=DPO/RLHF; P5=evaluation

**10-B — Kritik Kodlar (Boşluklu)**

```python
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM

base = AutoModelForCausalLM.from_pretrained(model_name)
config = LoraConfig(
    r=[U10-01: ______],
    lora_alpha=[U10-02: ______],
    lora_dropout=0.05,
    target_modules=[U10-03: ______],
    task_type=[U10-04: ______]
)
model = [U10-05: ______](base, config)
model.print_trainable_parameters()
# DPO aşaması için veri genelde (prompt, chosen, [U10-06: ______]) üçlüsüdür.
```

Cevap Anahtarı: U10-01=8/16; U10-02=16/32; U10-03=['q_proj','v_proj']; U10-04='CAUSAL_LM'; U10-05=get_peft_model; U10-06=rejected

**10-C — Output / Davranış Tahmini**

```python
trainable = 12_000_000
total = 8_000_000_000
print(round(trainable / total, 4))
print(trainable < total)
```

Cevap Anahtarı: `0.0015`; `True`

**Kod Hatası ve Nedeni**

```python
config = LoraConfig(r=8, target_modules=[], task_type='CAUSAL_LM')
```

Cevap Anahtarı: `target_modules` boşsa LoRA hiçbir kritik projeksiyona uygulanmaz; `q_proj`/`v_proj` gibi hedefler verilmelidir.

**10-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | Fine-Tuning, PEFT, LoRA ve Alignment konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | SFT instruction-response verisiyle supervised adaptasyon yapar. | | |
| 3 | Fine-Tuning, PEFT, LoRA ve Alignment için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | Fine-Tuning, PEFT, LoRA ve Alignment sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. Fine-Tuning, PEFT, LoRA ve Alignment ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**10-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | SFT instruction-response verisiyle supervised adaptasyon yapar ________. |
| 2 | LoRA düşük rank adaptör eğitir; ana ağırlıklar çoğu zaman donar ________. |
| 3 | DPO/RLHF/GRPO preference alignment ailesindedir ________. |
| 4 | Fine-Tuning, PEFT, LoRA ve Alignment pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) kritik ifade; 2) kritik ifade; 3) kritik ifade; 4) LoRA

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Ouyang, L., et al. (2022). *Training language models to follow instructions with human feedback* (InstructGPT). [arXiv:2203.02155](https://arxiv.org/abs/2203.02155)
- Zhou, C., et al. (2023). *LIMA: Less Is More for Alignment.* [arXiv:2305.11206](https://arxiv.org/abs/2305.11206)
- Hu, E. J., et al. (2021). *LoRA: Low-Rank Adaptation of Large Language Models.* [arXiv:2106.09685](https://arxiv.org/abs/2106.09685)
- Aghajanyan, A., Zettlemoyer, L., & Gupta, S. (2020). *Intrinsic Dimensionality Explains the Effectiveness of Language Model Fine-Tuning.* [arXiv:2012.13255](https://arxiv.org/abs/2012.13255)
- Dettmers, T., et al. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs.* [arXiv:2305.14314](https://arxiv.org/abs/2305.14314)
- Schulman, J., et al. (2017). *Proximal Policy Optimization Algorithms.* [arXiv:1707.06347](https://arxiv.org/abs/1707.06347)
- Rafailov, R., et al. (2023). *Direct Preference Optimization: Your Language Model is Secretly a Reward Model.* [arXiv:2305.18290](https://arxiv.org/abs/2305.18290)
- Shao, Z., et al. (2024). *DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models* (GRPO). [arXiv:2402.03300](https://arxiv.org/abs/2402.03300)
- DeepSeek-AI (2025). *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning.* [arXiv:2501.12948](https://arxiv.org/abs/2501.12948)
- Grattafiori, A., et al. (2024). *The Llama 3 Herd of Models.* [arXiv:2407.21783](https://arxiv.org/abs/2407.21783)
- Devlin, J., et al. (2018). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding.* [arXiv:1810.04805](https://arxiv.org/abs/1810.04805)
- Kod: [huggingface/trl](https://github.com/huggingface/trl/tree/f2b8353877d827aee5d71348a8fd0ab64095db51), [huggingface/peft](https://github.com/huggingface/peft/tree/f65931fd144f37ceb796831e6acefd99402a32bb), [microsoft/LoRA](https://github.com/microsoft/LoRA/tree/c4593f060e6a368d7bb5af5273b8e42810cdef90), [artidoro/qlora](https://github.com/artidoro/qlora/tree/7f4e95a68dc076bea9b3a413d2b512eca6d004e5)
