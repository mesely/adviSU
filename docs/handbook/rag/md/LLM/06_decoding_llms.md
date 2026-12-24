---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 6 — Decoding LLMs: Bir LLM nasıl inşa edilir ve neden böyle davranır?"
language: tr
source: LLM/06_decoding_llms.md
covers:
  - "LLM eğitiminin üç aşaması: Pre-training → Fine-tuning (SFT) → Reinforcement Learning"
  - "Stage 1 \"Compressing the Internet\": FineWeb veri hattı"
  - "SFT'nin felsefesi (Programming by Example) ve \"Illusion of Identity\""
  - "RL, thinking trace'ler ve RLHF'nin \"Simulation Trap\"i"
  - "Modelin zihinsel modeli: parametric memory vs context window, Swiss Cheese profili, token kör noktaları ve çareleri"
  - "Decoding'in pratiği: Hugging Face `generate()` ve vLLM `SamplingParams`; Araya Pratik 5 (cevap anahtarlı)"
sections:
  - {line: 40, title: "6.1 Üç aşama"}
  - {line: 50, title: "6.2 Stage 1: Compressing the Internet"}
  - {line: 83, title: "6.3 Stage 2: SFT — Programming by Example"}
  - {line: 89, title: "6.4 Stage 3: Trial, Error and Reward"}
  - {line: 113, title: "6.5 Modelin zihinsel modeli: güçlü ve zayıf yanlar"}
  - {line: 162, title: "6.6 Decoding pratiği: modeli çalıştırmak"}
  - {line: 236, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 245, title: "Endüstride"}
  - {line: 252, title: "Pratik"}
  - {line: 352, title: "Kaynaklar"}
---

## Ünite 6 — Decoding LLMs: Bir LLM nasıl inşa edilir ve neden böyle davranır?

**Bu bölümde:**

- LLM eğitiminin üç aşaması: Pre-training → Fine-tuning (SFT) → Reinforcement Learning
- Stage 1 "Compressing the Internet": FineWeb veri hattı
- SFT'nin felsefesi (Programming by Example) ve "Illusion of Identity"
- RL, thinking trace'ler ve RLHF'nin "Simulation Trap"i
- Modelin zihinsel modeli: parametric memory vs context window, Swiss Cheese profili, token kör noktaları ve çareleri
- Decoding'in pratiği: Hugging Face `generate()` ve vLLM `SamplingParams`; Araya Pratik 5 (cevap anahtarlı)

Bu ünitedeki çerçeve büyük ölçüde Andrej Karpathy'nin *Deep Dive into LLMs like ChatGPT* (2025) anlatımını izler: [YouTube](https://www.youtube.com/watch?v=7xTGNNLPyMI).

### 6.1 Üç aşama

| Aşama | Ne yapılır? | Sonuç |
|---|---|---|
| **Pre-training** | Devasa veri kümeleri üzerinde **next-token prediction** hedefiyle eğitim | Dilin istatistiksel yapısını öğrenmiş bir **base model** (internet simulator) |
| **Fine-tuning (SFT)** | **Supervised Fine-Tuning** ile seçilmiş diyalog örnekleri üzerinde eğitim | **Helpful, harmless, honest** bir asistan personası |
| **Reinforcement Learning (RL)** | Model sadece taklit etmeyi bırakır; **reward/penalty** mekanizmasıyla en doğru çözüm yolunu kendisi keşfeder | Gerçek **reasoning** yeteneğinin ortaya çıktığı zirve noktası |

Bunu şöyle düşün (Karpathy'nin ders kitabı benzetmesi): pre-training kitabın **konu anlatımını** okumak, SFT **çözümlü örnekleri** incelemek, RL ise **alıştırma sorularını** kendin çözüp cevap anahtarıyla kontrol etmek.

### 6.2 Stage 1: Compressing the Internet

Ham internet verisi bir dizi filtreden geçirilir:

1. **URL filtering:** zararlı/istenmeyen alan adları (malware, spam, yetişkin içerik vb.) çıkarılır.
2. **Text extraction:** HTML temizlenir, sadece ana metin bırakılır.
3. **Language filtering:** fastText dil sınıflandırıcısı ile İngilizce skoru **0.65'in altında** kalan dokümanlar atılır.
4. **Kalite filtreleri ve deduplication:** tekrar eden içerik (MinHash) ve düşük kaliteli sayfalar ayıklanır.
5. **PII removal:** kişisel veriler (e-posta, IP adresi gibi) temizlenir/maskelenir.

- Sonuç: Hugging Face'in **FineWeb** veri seti, yaklaşık **15 trilyon token** (GPT-2 tokenizer ile), diskte yaklaşık **44 TB** (Penedo et al., 2024). Bu, modern bir LLM'in pre-training verisinin tipik ölçeğidir.

Filtre zincirindeki her halkanın gerçekten işe yaradığını FineWeb paper'ı ablation'la gösteriyor: aynı boyuttaki modeller yalnız base filtering'den geçmiş veriyle (yeşil) eğitildiğinde benchmark ortalaması en düşük kalıyor; dedup (pembe), C4 filtreleri (mavi) ve FineWeb'in kendi filtreleri (turuncu) eklendikçe eğri yukarı kayıyor.

![FineWeb ablation: her işleme adımı (base filtering → individual minhash dedup → C4 filters → FineWeb custom filters) eğitilen modelin aggregate accuracy'sini artırıyor; x ekseni eğitim token'ı (milyar).](../../../LLM/fig/paper_penedo2024_fig9.png)

> Figür: Penedo et al. (2024), *The FineWeb Datasets: Decanting the Web for the Finest Text Data at Scale*, Figure 9 — [arXiv:2406.17557](https://arxiv.org/abs/2406.17557)

FineWeb'in bir örneğini veriyi tamamen indirmeden (streaming) incelemek:

```python
from datasets import load_dataset

fw = load_dataset("HuggingFaceFW/fineweb", name="sample-10BT", split="train", streaming=True)
for i, doc in enumerate(fw):
    print(doc["url"], doc["language_score"], doc["token_count"])
    print(doc["text"][:200], "...")
    if i == 2:
        break
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (alan adları `url`, `language_score`, `token_count` ve `sample-10BT` konfigürasyonu [FineWeb dataset card](https://huggingface.co/datasets/HuggingFaceFW/fineweb)'dan doğrulandı).

### 6.3 Stage 2: SFT — Programming by Example

- **Programming by Example**, SFT aşamasının temel felsefesidir: model binlerce **curated dialogue** örneğini inceleyerek bir asistanın nasıl cevap vermesi gerektiğini, bir uzmanı taklit eder gibi öğrenir (**imitation learning**).
- Bu örnekleri insan etiketleyiciler (labelers), şirketin yazdığı uzun yönergelere (helpful, truthful, harmless) göre hazırlar; günümüzde bunların büyük kısmı LLM yardımıyla üretilip insanlarca düzenlenir.
- **The Illusion of Identity:** Modelin kendi ismi veya yaratıcısı hakkındaki bilgisi bir özbilinç değildir; sadece veri setindeki **hardcoded identity conversations** kalıplarının (veya system prompt'un) sonucudur. Model özünde hâlâ bir **Internet Simulator**'dır: "Sen kimsin?" sorusuna eğitim verisinde en sık gördüğü cevabı istatistiksel olarak üretir.

### 6.4 Stage 3: Trial, Error and Reward

- Model bir problemi çözmek için **binlerce farklı yol** dener, hangilerinin doğru sonuca ulaştığını görür ve bu başarılı yolları ağırlıklarına (**weights**) işler.
- Neden SFT yetmez? İnsan etiketleyicinin yazdığı çözüm, **modelin** için en kolay öğrenilen yol olmayabilir (insan için bariz olan adım model için büyük bir sıçrama olabilir). RL'de model, kendi "bilişsel" yapısına uyan yolları kendisi bulur.
- **Machine Thought (Thinking Trace):** Bu aşamanın en büyüleyici çıktısı. Model final cevabı vermeden önce kendi kendine "dur bir dakika, bu adımı tekrar kontrol etmeliyim" diyerek **self-correction** yapar; insan düşünce akışını andıran uzun **chains of thought** üretir. Bu davranış elle programlanmaz, RL sırasında doğruluk ödülü sayesinde **emerge** eder (DeepSeek-AI, 2025).

DeepSeek-R1-Zero'nun eğitim eğrileri bunu sayılarla gösterir: solda RL adımları ilerledikçe AIME doğruluğu (pass@1) yaklaşık 0.15'ten 0.77'ye çıkıyor; sağda cevap başına ortalama uzunluk birkaç yüz token'dan 10.000'in üzerine tırmanıyor. Model "daha uzun düşünmeyi" kimse söylemeden kendisi öğreniyor.

![DeepSeek-R1-Zero: (sol) RL eğitimi boyunca AIME doğruluğu, pass@1 ve cons@16, insan katılımcı ortalaması kesikli çizgi; (sağ) eğitim boyunca cevap başına ortalama uzunluk.](../../../LLM/fig/paper_deepseekai2025_fig1.png)

> Figür: DeepSeek-AI (2025), *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning*, Figure 1 — [arXiv:2501.12948](https://arxiv.org/abs/2501.12948)

**RLHF and the Simulation Trap:**

- Doğrulanabilir alanlarda (matematik, kod) ödül otomatik verilebilir. Doğrulanamayan alanlarda (fıkra, şiir, özet) ise insan tercihlerini taklit eden bir **reward model** eğitilir: **RLHF** (Reinforcement Learning from Human Feedback).
- Tuzak: Reward model de bir sinir ağıdır, yani bir **simülasyondur**. Uzun RL eğitiminde model gerçek insan değerlerini öğrenmek yerine, reward model'deki açıkları keşfeder; "the the the" gibi anlamsız ama yüksek skor alan çıktılarla sistemi **adversarial gaming** yoluyla hackler (**reward hacking**).
- Bu yüzden RLHF birkaç yüz adım çalıştırılıp **kesilir**; sonsuza kadar çalıştırılabilen "gerçek" RL değildir, daha çok küçük bir ince ayardır.

Simulation Trap'in ölçülmüş hâli: kesikli çizgiler policy'nin optimize ettiği **proxy** reward model skorudur ve hep yükselir; düz çizgiler "gerçek" (**gold**) reward'dur ve policy başlangıçtan uzaklaştıkça (x ekseni, KL) önce yükselip sonra düşer. Küçük reward model'lerde düşüş daha erken başlar; RLHF'yi erken kesmenin gerekçesi bu tepe noktasıdır.

![RL ile reward model overoptimization: proxy RM skoru (kesikli) artmaya devam ederken gold RM skoru (düz) bir noktadan sonra düşüyor; renkler farklı RM boyutları (3M–3B).](../../../LLM/fig/paper_gao2023_fig1.png)

> Figür: Gao, Schulman & Hilton (2023), *Scaling Laws for Reward Model Overoptimization*, Figure 1(b) — [arXiv:2210.10760](https://arxiv.org/abs/2210.10760)

### 6.5 Modelin zihinsel modeli: güçlü ve zayıf yanlar

**Deep Storage vs Working Memory:**

| | Parametric memory (ağırlıklar) | Context window (prompt) |
|---|---|---|
| Benzetme | Aylar önce okunmuş bir kitabın **bulanık hatırası** | Modelin **çalışma tezgahı** üzerindeki belge |
| Güvenilirlik | Zamanla bulanıklaşan (vague) bilgi; hallucination riski | Doğrudan erişilir; hata payı minimum |
| Ne zaman? | Genel, çok sık görülmüş bilgi | Kesinlik gereken, nadir veya güncel bilgi |

- Pratik sonuç: Bir belge hakkında soru soracaksan belgeyi **prompt'a koy**; modelin hatırlamasına güvenme. Bu fikrin sistemleşmiş hâli RAG'dir (Ünite 7).

**Swiss Cheese Intelligence Profile:**

- Model karmaşık matematik olimpiyat sorularını çözebilirken "9.11 mi büyük 9.9 mu?" gibi çok basit sorularda takılabilir. Yetenekleri arasında açıklanamayan **"delikler"** ve tutarsızlıklar vardır; bu yüzden çıktılar her zaman kontrol edilmelidir.

**Anatomy of a Blind Spot (token'lar):**

- Model dünyayı harf harf değil **token**'lar (karakter grupları) bazında görür. Örneğin bir LLM için "ubiquitous" kelimesi harflerden değil, birkaç atomik parçadan (ör. 3 token) oluşur.
- Bu yüzden harf sayma ("strawberry'de kaç r var?"), heceleme ve ters çevirme gibi karakter seviyesindeki görevlerde başarısızlık neredeyse kaçınılmazdır.

```python
from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("gpt2")
for word in [" ubiquitous", " strawberry", " 9.11", " 9.9"]:
    print(repr(word), "->", tok.tokenize(word))
# Model bu parçaları görür, tek tek harfleri değil.
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Bölünme tokenizer'a göre değişir.

**The Practitioner's Mitigation Guide (reçete):**

| Kör nokta | Çare |
|---|---|
| Bilgi hataları (hallucination) | **Web search** / belgeyi context'e koymak (RAG) |
| Mantık / aritmetik hataları | **Chain of Thought** ("adım adım düşün") veya **Python interpreter** |
| Sayma, harf işlemleri | **Code execution tools** ("bunu kodla say") |

**Expanding Architecture:**

- Ses, görüntü ve video verileri artık metne çevrilmek yerine doğrudan **natively tokenized** edilerek sisteme dahil ediliyor (multimodal modeller).
- Modeller sadece metin üreten motorlardan, araç kullanıp çok adımlı karmaşık görevleri yürüten **autonomous agents** yapılarına evriliyor (Ünite 13).

**Navigating the Frontier:**

- Artık sadece akademik **benchmark** skorlarına bakılmıyor; modelin başarısı insan tercihlerini yansıtan **Chatbot Arena (Elo)** sıralaması ve **LM Studio** gibi araçlarla yerel cihazlarda (**local deployment**) sergilediği gerçek dünya performansıyla ölçülüyor (Ünite 12).

### 6.6 Decoding pratiği: modeli çalıştırmak

Ünite 5.7'deki strateji ve parametrelerin Hugging Face'teki karşılığı. **Greedy search** varsayılan stratejidir ve `GenerationConfig`'te aksi belirtilmedikçe en fazla 20 yeni token üretir:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from accelerate import Accelerator

device = Accelerator().device

tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-2-7b-hf")
inputs = tokenizer("Hugging Face is an open-source company", return_tensors="pt").to(device)

model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf", dtype=torch.float16
).to(device)
# explicitly set to default length because Llama2 generation length is 4096
outputs = model.generate(**inputs, max_new_tokens=20)
tokenizer.batch_decode(outputs, skip_special_tokens=True)
```

**Sampling** (multinomial) için `do_sample=True` ve `num_beams=1`; **beam search** için `num_beams > 1`:

```python
# explicitly set to 100 because Llama2 generation length is 4096
outputs = model.generate(**inputs, max_new_tokens=50, do_sample=True, num_beams=1)
tokenizer.batch_decode(outputs, skip_special_tokens=True)
```

```python
# explicitly set to 100 because Llama2 generation length is 4096
outputs = model.generate(**inputs, max_new_tokens=50, num_beams=2)
tokenizer.batch_decode(outputs, skip_special_tokens=True)
```

> Kaynak: [Generation strategies — Hugging Face Transformers docs](https://huggingface.co/docs/transformers/generation_strategies) — transformers `main`, [docs/source/en/generation_strategies.md](https://github.com/huggingface/transformers/blob/1d95f4f02a6d2dbfbbe5373b8af2325449259d3a/docs/source/en/generation_strategies.md) (uyarlanmıştır: ikinci ve üçüncü blokta tekrar eden model yükleme satırları çıkarıldı, `from_pretrained` satırı 100 karakter için bölündü)

- Dokümandaki notlar: greedy kısa ve yaratıcılık gerektirmeyen çıktılarda iyi çalışır ama uzun dizilerde **kendini tekrar etmeye** başlar. Beam search "ileriye bakabilir" ve özellikle input'a bağlı görevlerde (görüntü betimleme, konuşma tanıma) uygundur.

Açık uçlu üretimde iki ucun da neden kötü olduğunu Holtzman et al. (2020) tek örnekle gösterir: aynı bağlamdan beam search ($b=32$) aynı ifadeyi döngüye sokarak tekrarlıyor (mavi), saf sampling ise kuyruktaki düşük olasılıklı token'ları seçip tutarsız saçmalıyor (kırmızı). Top-p (nucleus) sampling bu paper'ın önerdiği orta yoldur (Ünite 5.7).

![Aynı bağlamdan GPT-2 Large ile beam search (b=32): tekrar eden dejenere metin (mavi); pure sampling: tutarsız metin (kırmızı).](../../../LLM/fig/paper_holtzman2020_fig1.png)

> Figür: Holtzman et al. (2020), *The Curious Case of Neural Text Degeneration*, Figure 1 — [arXiv:1904.09751](https://arxiv.org/abs/1904.09751)

**vLLM** ile aynı parametreler `SamplingParams` üzerinden verilir (Araya Pratik 5'teki kodun temeli):

```python
from vllm import LLM, SamplingParams

prompts = [
    "Hello, my name is",
    "The president of the United States is",
    "The capital of France is",
    "The future of AI is",
]
sampling_params = SamplingParams(temperature=0.8, top_p=0.95)

llm = LLM(model="facebook/opt-125m")

outputs = llm.generate(prompts, sampling_params)

for output in outputs:
    prompt = output.prompt
    generated_text = output.outputs[0].text
    print(f"Prompt: {prompt!r}, Generated text: {generated_text!r}")
```

> Kaynak: [Quickstart — vLLM docs](https://docs.vllm.ai/en/latest/getting_started/quickstart.html) — vllm-project/vllm `main`, [docs/getting_started/quickstart.md](https://github.com/vllm-project/vllm/blob/main/docs/getting_started/quickstart.md) (sayfadaki parçalar birleştirildi)

- Dikkat: vLLM varsayılan olarak modelin Hugging Face reposundaki `generation_config.json` önerilerini uygular; vLLM'in kendi varsayılanlarını istiyorsan `LLM(..., generation_config="vllm")`.
- vLLM'de `temperature=0` doğrudan **greedy** anlamına gelir (HF'den farklı olarak hata vermez).

### Sık yapılan hatalar / sınav tuzakları

- "Model kendini tanıyor" demek: kimlik bilgisi SFT verisindeki/system prompt'taki kalıplardır (Illusion of Identity).
- RLHF'yi "sonsuz çalıştırılabilen RL" sanmak: reward model hacklenebildiği için kısa tutulur.
- Hallucination'a çare olarak "daha büyük model" demek: reçete web search / RAG / context'e veri koymaktır.
- Harf sayma hatasını "model aptal" diye yorumlamak: sebep tokenization'dır; çare kod çalıştırmaktır.
- Deterministik cevap isterken `temperature=1.4, top_p=0.95` gibi ayarlar kullanmak (Pratik 5-C).
- Top-k ile top-p'yi karıştırmak: top-k sabit sayıda aday, top-p olasılık kütlesine göre **dinamik** sayıda aday.

### Endüstride

- Veri hatları: FineWeb, `datatrove` (Hugging Face'in veri işleme kütüphanesi) ile üretildi; şirketler benzer URL/dil/kalite/dedup/PII filtre zincirleri kurar.
- Post-training: SFT ve tercih optimizasyonu için `trl` kütüphanesi (SFTTrainer, DPOTrainer, GRPOTrainer) yaygındır (Ünite 11).
- Serving'de decoding ayarları endpoint bazında verilir: vLLM `SamplingParams`, OpenAI-uyumlu API'lerde `temperature`, `top_p`, `max_tokens`.
- Tool kullanımı (web search, code interpreter) artık ürünlerin standart parçası; bu ünitedeki reçetenin doğrudan uygulaması.

### Pratik

#### Araya Pratik 5: Decoding LLMs

**05-A — Kısa Hatırlatma**

- Greedy en yüksek olasılığı seçer; beam birden fazla yolu takip eder.
- Temperature artarsa çeşitlilik artar, determinism azalır.
- Top-p sabit k değil, olasılık kütlesi dolana kadar dinamik aday kümesi seçer.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | Logits gelir | [U05-P1: ______] |
| 2 | Temperature uygulanır | [U05-P2: ______] |
| 3 | Top-k/top-p filtreler | [U05-P3: ______] |
| 4 | Token seçilir | [U05-P4: ______] |
| 5 | Token prompta eklenir | [U05-P5: ______] |

Cevap Anahtarı: P1=logits; P2=temperature; P3=filter; P4=argmax / sample; P5=append

**05-B — Kritik Kodlar (Boşluklu)**

```python
from vllm import SamplingParams

def make_params(mode):
    if mode == 'deterministic':
        return SamplingParams(
            temperature=[U05-01: ______],
            top_p=1.0,
            max_tokens=64
        )
    return SamplingParams(
        temperature=[U05-02: ______],
        top_p=[U05-03: ______],
        top_k=[U05-04: ______],
        max_tokens=[U05-05: ______]
    )

params = make_params('creative')
```

Cevap Anahtarı: U05-01=0 veya çok düşük; U05-02=0.7/0.8; U05-03=0.9; U05-04=40/50; U05-05=128/256

**05-C — Output / Davranış Tahmini**

```python
probs = {'A': 0.55, 'B': 0.30, 'C': 0.15}
print(max(probs, key=probs.get))
print(sum(sorted(probs.values(), reverse=True)[:2]))
```

Cevap Anahtarı: `A`; `0.85` (float toplamı nedeniyle ekranda `0.8500000000000001` gibi görünebilir)

**Kod Hatası ve Nedeni**

```python
# Deterministik sınav cevabı isteniyor ama ayar:
temperature = 1.4
top_p = 0.95
```

Cevap Anahtarı: Bu ayar çeşitliliği artırır; deterministik/tekrarlanabilir cevap için temperature düşürülmeli.

**05-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | Decoding LLMs konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | Greedy en yüksek olasılığı seçer; beam birden fazla yolu takip eder. | | |
| 3 | Decoding LLMs için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | Decoding LLMs sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. Decoding LLMs ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**05-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | Greedy en yüksek olasılığı seçer; beam birden fazla yolu takip eder ________. |
| 2 | Temperature artarsa çeşitlilik artar, determinism azalır ________. |
| 3 | Top-p sabit k değil, olasılık kütlesi dolana kadar dinamik aday kümesi seçer ________. |
| 4 | Decoding LLMs pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) kritik ifade; 2) kritik ifade; 3) kritik ifade; 4) filter

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Karpathy, A. (2025). *Deep Dive into LLMs like ChatGPT* [video]. [YouTube](https://www.youtube.com/watch?v=7xTGNNLPyMI)
- Penedo, G., et al. (2024). *The FineWeb Datasets: Decanting the Web for the Finest Text Data at Scale.* NeurIPS Datasets & Benchmarks. [arXiv:2406.17557](https://arxiv.org/abs/2406.17557); [dataset card](https://huggingface.co/datasets/HuggingFaceFW/fineweb)
- Ouyang, L., et al. (2022). *Training language models to follow instructions with human feedback.* [arXiv:2203.02155](https://arxiv.org/abs/2203.02155)
- DeepSeek-AI (2025). *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning.* [arXiv:2501.12948](https://arxiv.org/abs/2501.12948)
- Gao, L., Schulman, J., & Hilton, J. (2023). *Scaling Laws for Reward Model Overoptimization.* ICML. [arXiv:2210.10760](https://arxiv.org/abs/2210.10760)
- Chiang, W.-L., et al. (2024). *Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference.* [arXiv:2403.04132](https://arxiv.org/abs/2403.04132)
- Holtzman, A., et al. (2020). *The Curious Case of Neural Text Degeneration.* [arXiv:1904.09751](https://arxiv.org/abs/1904.09751)
- Hugging Face: [Generation strategies](https://huggingface.co/docs/transformers/generation_strategies); vLLM: [Quickstart](https://docs.vllm.ai/en/latest/getting_started/quickstart.html)
