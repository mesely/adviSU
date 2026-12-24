---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 12 — LLM Evaluation: Metrikler, Benchmark'lar ve Ölçümün Sınırları"
language: tr
source: LLM/12_llm_evaluation.md
covers:
  - "Değerlendirme neden zor: doğrulanabilir vs açık uçlu görevler"
  - "Klasik metrikler ve kusurları: perplexity, BLEU/ROUGE, BERTScore, pass@k (ve production için pass^k)"
  - "Modern benchmark kategorileri: MMLU/MMLU-Pro, GSM8K/MATH → FrontierMath/HLE, long-context (NIAH, RULER)"
  - "LLM-as-a-Judge ve 4 temel bias; Türkçe değerlendirme (TR-MMLU, TurkishMMLU, TR-MTEB)"
  - "Goodhart yasası, contamination, vibes-based eval; RAG değerlendirmesi (Ragas dörtlüsü); Araya Pratik 11"
sections:
  - {line: 39, title: "12.1 Değerlendirme neden zordur? (açık uçlu üretim problemi)"}
  - {line: 48, title: "12.2 Klasik metrikler ve büyük kusurları"}
  - {line: 146, title: "12.3 Modern benchmark kategorileri (bilgi, mantık, kod)"}
  - {line: 167, title: "12.4 LLM-as-a-Judge"}
  - {line: 190, title: "12.5 Türkçe değerlendirme dünyası"}
  - {line: 202, title: "12.6 Kritik uyarılar: Goodhart yasası ve contamination"}
  - {line: 208, title: "12.7 RAG sistemini değerlendirmek (Ragas dörtlüsü)"}
  - {line: 251, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 261, title: "Endüstride"}
  - {line: 268, title: "Pratik"}
  - {line: 362, title: "Kaynaklar"}
---

## Ünite 12 — LLM Evaluation: Metrikler, Benchmark'lar ve Ölçümün Sınırları

**Bu bölümde:**

- Değerlendirme neden zor: doğrulanabilir vs açık uçlu görevler
- Klasik metrikler ve kusurları: perplexity, BLEU/ROUGE, BERTScore, pass@k (ve production için pass^k)
- Modern benchmark kategorileri: MMLU/MMLU-Pro, GSM8K/MATH → FrontierMath/HLE, long-context (NIAH, RULER)
- LLM-as-a-Judge ve 4 temel bias; Türkçe değerlendirme (TR-MMLU, TurkishMMLU, TR-MTEB)
- Goodhart yasası, contamination, vibes-based eval; RAG değerlendirmesi (Ragas dörtlüsü); Araya Pratik 11

*4 — Section 4: LLM Evaluation.pdf* belgesindeki en kritik noktaları, sınavda karşıma çıkabilecek **design reasoning** (tasarım gerekçelendirmesi) ve **failure analysis** (başarısızlık analizi) perspektifiyle yapılandırdım.

### 12.1 Değerlendirme neden zordur? (açık uçlu üretim problemi)

Sınıflandırma görevlerinde (spam tespiti gibi) **tek bir doğru cevap** varken, LLM'lerin ürettiği dilde "doğru" cevabın sınırı yoktur.

| Görev tipi | Örnek | Nasıl kontrol edilir |
|---|---|---|
| **Doğrulanabilir (verifiable)** | Çoktan seçmeli (MMLU), matematik (GSM8K), kod (HumanEval) | Bir kod parçası veya formülle **otomatik**: şık eşleşmesi, sayısal cevap, unit test |
| **Açık uçlu (open-ended)** | Özetleme, yaratıcı yazım, sohbet kalitesi | Öznel; "tek bir doğru" yok, milyonlarca geçerli çıktı olabilir → insan, LLM-judge, referans tabanlı metrikler |

### 12.2 Klasik metrikler ve büyük kusurları

Klasik metrikler LLM'lerden on yıllar önce doğmuştur; bugün sadece **ucuz birer sağlık kontrolü (sanity check)** olarak kullanılırlar.

#### Perplexity

- Modelin bir metni ne kadar iyi tahmin ettiğini ölçer; **düşük değer daha iyidir**:

$$
\text{PPL}(x_{1:N}) = \exp\left(-\frac{1}{N} \sum_{i=1}^{N} \log p_\theta(x_i \mid x_{<i})\right)
$$

- $N$: token sayısı; parantez içi ortalama cross-entropy. Sezgi: model her adımda ortalama "kaç seçenek arasında kararsız" kalıyor (PPL = 10 ≈ 10 eşit olası token arasında seçim).
- **Dikkat:** Sadece modelin metne ne kadar **"şaşırdığını"** söyler; doğruluk, yardımseverlik veya mantık hakkında bilgi vermez. Ayrıca **farklı tokenizer** kullanan modeller arasında doğrudan kıyaslanamaz (token sayısı $N$ ve olasılık uzayı farklı; karşılaştırma için bits-per-byte gibi tokenizer'dan bağımsız normalizasyon gerekir).

#### BLEU ve ROUGE

- Kelime (**n-gram**) çakışmasına bakarlar: BLEU precision odaklı (makine çevirisi; Papineni et al., 2002), ROUGE recall odaklı (özetleme; Lin, 2004).
- Anlama değil **yüzeysel benzerliğe** odaklanırlar. "Kedi halıda oturdu" ile "Felin kilim üzerinde dinlendi" anlamsal olarak aynı olsa da BLEU skoru sıfıra yakındır.

```python
>>> predictions = ["hello there general kenobi","foo bar foobar"]
>>> references = [
...     ["hello there general kenobi"],
...     ["foo bar foobar"]
... ]
>>> bleu = evaluate.load("bleu")
>>> results = bleu.compute(predictions=predictions, references=references)
>>> print(results)
{'bleu': 1.0, 'precisions': [1.0, 1.0, 1.0, 1.0], 'brevity_penalty': 1.0, 'length_ratio': 1.0,
 'translation_length': 7, 'reference_length': 7}
```

> Kaynak: [huggingface/evaluate — metrics/bleu/README.md](https://github.com/huggingface/evaluate/blob/a5db2ad54aaeadf15c7aa1f056bc6f7bbeeb7e5f/metrics/bleu/README.md#L84-L94) — 🤗 Evaluate (çıktı satırı 100 karakter için bölündü)

#### BERTScore

- Kelimelerin yüzeysel formuna değil, **embedding uzayındaki anlamsal benzerliğine** bakar: aday ve referanstaki token'ların contextual embedding'leri arasında cosine similarity ile greedy eşleşme yapar, precision/recall/F1 üretir (Zhang et al., 2019).
- Klasik metriklere göre **insan yargısıyla daha yüksek korelasyon** gösterir.

```python
from evaluate import load
bertscore = load("bertscore")
predictions = ["hello there", "general kenobi"]
references = ["hello there", "general kenobi"]
results = bertscore.compute(predictions=predictions, references=references, lang="en")
```

> Kaynak: [huggingface/evaluate — metrics/bertscore/README.md](https://github.com/huggingface/evaluate/blob/a5db2ad54aaeadf15c7aa1f056bc6f7bbeeb7e5f/metrics/bertscore/README.md#L35-L41) — 🤗 Evaluate

#### Pass@k (ve pass^k)

- **Kod üretimi için standarttır.** Modelden $k$ adet çözüm üretilir; **en az biri** unit testleri geçerse problem çözülmüş sayılır.
- $k$ örneği doğrudan almak yüksek varyanslıdır; Chen et al. (2021) $n \geq k$ örnek üretip $c$ tanesi doğruysa **yansız tahminci** kullanır:

$$
\text{pass@}k = \mathbb{E}_{\text{problems}}\left[1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}\right]
$$

- $n$: problem başına üretilen örnek; $c$: testleri geçen örnek; kesir = "$k$ örneğin hepsinin yanlış olanlardan seçilme olasılığı".

HumanEval'de bir "problem" böyle görünür: modele fonksiyon imzası ve docstring (beyaz kısım) verilir, model gövdeyi (sarı kısım) tamamlar; doğruluk, gizli unit testlerin geçip geçmediğiyle ölçülür. Üç örnek kolaydan zora sıralanmıştır (Codex-12B'nin tek örnekte doğru çözme olasılıkları paper'da sırasıyla 0.9, 0.17 ve 0.005).

![HumanEval'den üç örnek problem: incr_list, solution (çift pozisyondaki tek sayıların toplamı) ve encode/decode_cyclic; beyaz: prompt, sarı: modelin ürettiği doğru tamamlama.](../../../LLM/fig/paper_chen2021_fig2.png)

> Figür: Chen et al. (2021), *Evaluating Large Language Models Trained on Code*, Figure 2 — [arXiv:2107.03374](https://arxiv.org/abs/2107.03374)

```python
def estimate_pass_at_k(
    num_samples: Union[int, List[int], np.ndarray],
    num_correct: Union[List[int], np.ndarray],
    k: int
) -> np.ndarray:
    """
    Estimates pass@k of each problem and returns them in an array.
    """

    def estimator(n: int, c: int, k: int) -> float:
        """
        Calculates 1 - comb(n - c, k) / comb(n, k).
        """
        if n - c < k:
            return 1.0
        return 1.0 - np.prod(1.0 - k / np.arange(n - c + 1, n + 1))

    if isinstance(num_samples, int):
        num_samples_it = itertools.repeat(num_samples, len(num_correct))
    else:
        assert len(num_samples) == len(num_correct)
        num_samples_it = iter(num_samples)

    return np.array([estimator(int(n), int(c), k) for n, c in zip(num_samples_it, num_correct)])
```

> Kaynak: [openai/human-eval — human_eval/evaluation.py](https://github.com/openai/human-eval/blob/b9453e8f1865df0a0057a1383767caa400acfbcf/human_eval/evaluation.py#L13-L36) — satır 13–36. `np.prod(...)` ifadesi büyük binom katsayılarını hesaplamadan aynı oranı sayısal olarak kararlı biçimde verir.

- **pass^k** (pass-hat-k; Yao et al., 2024, τ-bench): $k$ denemenin **hepsinin** başarılı olma olasılığı. pass@k "en az bir kez" (araştırma demosu), pass^k "her seferinde" (**production standardı**, Ünite 14). $k$ arttıkça pass@k artar, pass^k düşer.

### 12.3 Modern benchmark kategorileri (bilgi, mantık, kod)

| Benchmark | Ne ölçer | Not / sınır |
|---|---|---|
| **MMLU** | 57 konuda akademik bilgi | Sadece çoktan seçmeli (A/B/C/D) seçme yeteneği; serbest metin üretimini değil |
| **MMLU-Pro** | MMLU'nun zorlaştırılmış hâli | **10 şık** (A–J), daha çok reasoning gerektiren sorular; şans başarısı %25 → %10 |
| **GSM8K** | İlkokul düzeyi çok adımlı matematik | Modern modeller **doygunluğa (saturation)** ulaştı |
| **MATH** | Yarışma matematiği | Üst modeller için de doymaya yakın |
| **FrontierMath, HLE** (Humanity's Last Exam) | Araştırma düzeyi matematik / uzman soruları | Doygunluk sonrası yeni zor benchmark'lar |
| **HumanEval** | Python fonksiyon üretimi, unit test | pass@k ile raporlanır |
| **NIAH** (Needle In A Haystack) | Dev bir metin yığınına gizlenmiş tek bir cümleyi ("iğne") bulma | Sadece **retrieval**'ı ölçer |
| **RULER** | Uzun bağlamda çok iğne, takip, toplama, QA | Gerçek uzun-bağlam reasoning için daha güvenilir (sentez gerektirir) |

- Sezgi: NIAH'ta %100 alan bir model, aynı uzunlukta iki bilgiyi birleştirmesi gereken RULER görevinde ciddi düşebilir; "context window = 1M" ile "1M token'ı etkin kullanır" aynı şey değildir.

MMLU sorularının biçimi, tablodaki "sadece çoktan seçmeli" sınırını somutlaştırır: her soru dört şıklıdır ve model yalnızca doğru harfi seçerek puan alır. Örnekler Conceptual Physics ve College Mathematics görevlerinden:

![MMLU'dan iki örnek soru (Conceptual Physics ve College Mathematics); dört şık, doğru cevap yeşil tikle işaretli.](../../../LLM/fig/paper_hendrycks2021_fig4.png)

> Figür: Hendrycks et al. (2020; ICLR 2021), *Measuring Massive Multitask Language Understanding*, Figure 4 — [arXiv:2009.03300](https://arxiv.org/abs/2009.03300)

### 12.4 LLM-as-a-Judge

İnsan değerlendirmesi yavaş ve pahalı olduğu için, güçlü bir modeli (ör. GPT-4o) başka modellerin çıktılarını **puanlamak** veya **ikili karşılaştırmak** (pairwise) için kullanma yöntemi (Zheng et al., 2023, MT-Bench / Chatbot Arena).

MT-Bench'teki tipik bir pairwise değerlendirme: aynı MMLU sorusu ve takip sorusu iki asistana (LLaMA-13B = A, Vicuna-13B = B) sorulur, GPT-4 iki konuşmanın tamamını görüp hangisinin daha iyi olduğuna gerekçeli karar verir (burada A'nın tekrarlayan ve örneksiz cevabını işaretleyip B'yi seçiyor).

![MT-Bench örneği: bir MMLU sorusu ve takip sorusu üzerine Assistant A (LLaMA-13B) ve Assistant B (Vicuna-13B) cevapları ve GPT-4'ün gerekçeli hakem kararı.](../../../LLM/fig/paper_zheng2023_fig1.png)

> Figür: Zheng et al. (2023), *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, Figure 1 — [arXiv:2306.05685](https://arxiv.org/abs/2306.05685)

Hakem modellerin **4 temel önyargısı (bias)**:

1. **Position bias (konum önyargısı):** Hakemler genellikle ilk sunulan cevabı (bazen de sonuncuyu) seçmeye meyillidir. **Çözüm:** Pozisyonları değiştirip testi iki kez yap ve ortalamasını al (veya iki sıralamada tutarsızsa "berabere" say).
2. **Length / verbosity bias (uzunluk önyargısı):** İçi boş olsa bile daha uzun ve detaylı görünen cevapları daha çok beğenir. **Çözüm:** uzunluk kontrollü skor (ör. AlpacaEval LC), rubric'te kısalık kriteri.
3. **Self-preference (kendi sülalesini kayırma):** Bir model kendi ürettiği veya kendi ailesinden gelen çıktıları kayırmaya meyillidir. **Çözüm:** farklı aileden hakem / hakem paneli.
4. **Style bias (stil önyargısı):** Maddeli listeler kullanan, kendine güvenen ve profesyonel tonda yazan cevapları, **içerik hatalı olsa bile** daha yüksek puanlar. **Çözüm:** referans cevap veya doğrulanabilir kontrol ile birleştirmek.

Position bias'ın paper'daki canlı örneği: aynı iki cevap (Japonya'da iş görgü kuralları) GPT-4'e iki farklı sırayla verilir. A ilk sıradayken "A daha detaylı ve düzenli", B ilk sıradayken "B daha detaylı ve daha çok konuyu kapsıyor" diyor; yani karar içerikten değil sıradan geliyor. 1. maddedeki "pozisyonu değiştirip iki kez sor" çözümü tam bu yüzden var.

![Position bias örneği: aynı iki cevap için GPT-4, A birinci sıradayken A'yı, B birinci sıradayken B'yi daha iyi buluyor.](../../../LLM/fig/paper_zheng2023_fig11.png)

> Figür: Zheng et al. (2023), *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, Figure 11 — [arXiv:2306.05685](https://arxiv.org/abs/2306.05685)

### 12.5 Türkçe değerlendirme dünyası

İngilizce benchmark'ları sadece Türkçe'ye çevirmek (MMLU-TR gibi) yeterli değildir: **çeviri gürültüsü** ve **kültürel uyumsuzluk** (Amerikan hukuku/tarihi soruları gibi) sonuçları bozar.

| Benchmark | İçerik | Kullanım |
|---|---|---|
| **TR-MMLU** (Bayram et al., 2024) | Türk eğitim sistemindeki ~280 bin gerçek sınav sorusundan oluşan havuzdan seçilmiş **6.200** soru, 62 bölüm; çeviri içermez | Kültürel olarak "bizim topraklara basan" bilgi benchmark'ı |
| **TurkishMMLU** (Yüksel et al., 2024) | Lise müfredatından ~**10 bin** soru (10.032), 9 ders | Türkçe bilgi / müfredat |
| **TR-MTEB** (Baysan & Güngör, 2025) | 6 görev (classification, clustering, pair classification, retrieval, bitext mining, STS), 26 veri seti | Türkçe **embedding** modelleri ve **RAG** sistemleri için sentence representation kalitesi |

- Ünite 9.6'daki tokenizer fertility ile birlikte düşün: Türkçe'de iyi skor + düşük fertility = hem doğru hem ucuz model.

### 12.6 Kritik uyarılar: Goodhart yasası ve contamination

- **Goodhart yasası:** "Bir ölçü hedef hâline geldiğinde, iyi bir ölçü olmaktan çıkar." Modeller benchmark sorularına aşırı uyum (**overfit**) sağladıkça benchmark gerçek yeteneği ölçemez hâle gelir (leaderboard'a göre optimize etmek).
- **Contamination (kirlenme):** Benchmark sorularının **eğitim verisine sızması**. Model soruyu "çözmüyor", sadece ezberlediği cevabı geri çağırıyordur. Belirtiler: soru metnini harfiyen tamamlayabilmesi, yayın tarihinden sonraki sorularda ani düşüş. Çözümler: held-out / yeni yazılmış / periyodik yenilenen soru setleri (ör. LiveCodeBench), n-gram overlap kontrolü.
- **Vibes-based eval (hissiyat odaklı değerlendirme):** Endüstride birçok karar, benchmark'lardan ziyade mühendislerin modelleri kendi özel prompt'ları üzerinde **side-by-side** karşılaştırıp aldığı "daha keskin görünüyor" gibi hissiyatlara dayanır. Pratik ama ölçeklenmez ve bias'a açıktır; iyi pratik, bu "vibe" prompt'larını küçük, sabit bir **iç eval setine** dönüştürmektir.

### 12.7 RAG sistemini değerlendirmek (Ragas dörtlüsü)

**PhD TA sınav ipucu (short completion / design reasoning):** Sınavda bir RAG sistemini nasıl değerlendireceğin sorulursa sadece MAP veya nDCG (retrieval metrikleri, Ünite 7) dememelisin. **Ragas** çerçevesindeki şu dörtlüden bahsetmen seni öne geçirir (Es et al., 2023):

| Metrik | Soru | Neyi kontrol eder |
|---|---|---|
| **Faithfulness** (sadakat) | Cevap sadece verilen bağlamdan mı geliyor? | Halüsinasyon (generation) |
| **Answer relevance** (cevap uygunluğu) | Cevap gerçekten soruyu mu yanıtlıyor? | Konu dışı / eksik cevap (generation) |
| **Context precision** (bağlam hassasiyeti) | Getirilen parçalar gerçekten işe yarıyor mu, üst sıralarda mı? | Retriever'ın gürültüsü |
| **Context recall** (bağlam geri çağırma) | Doğru cevap için gereken tüm bilgiler dokümanlardan getirildi mi? | Retriever'ın kaçırdıkları |

Faithfulness tanımı:

$$
\text{Faithfulness} = \frac{\text{Cevaptaki, getirilen bağlamca desteklenen iddia sayısı}}{\text{Cevaptaki toplam iddia sayısı}}
$$

```python
from openai import AsyncOpenAI
from ragas.llms import llm_factory
from ragas.metrics.collections import Faithfulness

# Setup LLM
client = AsyncOpenAI()
llm = llm_factory("gpt-4o-mini", client=client)

# Create metric
scorer = Faithfulness(llm=llm)

# Evaluate
result = await scorer.ascore(
    user_input="When was the first super bowl?",
    response="The first superbowl was held on Jan 15, 1967",
    retrieved_contexts=[
        "The First AFL–NFL World Championship Game was an American football game "
        "played on January 15, 1967, at the Los Angeles Memorial Coliseum in Los Angeles."
    ],
)
print(f"Faithfulness Score: {result.value}")
```

> Kaynak: [Ragas — Faithfulness](https://github.com/vibrantlabsai/ragas/blob/8c63f10d500c44efbf24fdb9e2920de2104c321c/docs/concepts/metrics/available_metrics/faithfulness.md#L19-L41) — `docs/concepts/metrics/available_metrics/faithfulness.md` (uzun string 100 karakter için iki parçaya bölündü). Doküman çıktısı: `Faithfulness Score: 1.0`. Not: Ragas'ın kendisi de bir **LLM-as-a-judge**'dır; 12.4'teki bias'lar burada da geçerli.

### Sık yapılan hatalar / sınav tuzakları

- Perplexity'yi farklı tokenizer'lı modeller arasında karşılaştırmak.
- Düşük BLEU'yu "kötü cevap" sanmak: paraphrase'ler cezalandırılır.
- pass@k ile pass^k'yı karıştırmak: `any` vs `all` (Pratik 11-B/C). pass@k yüksek diye "production safe" denmez.
- MMLU-Pro'yu 4 şıklı sanmak: 10 şık.
- NIAH'ta başarıyı "uzun bağlamda reasoning yapabiliyor" diye yorumlamak.
- LLM-judge'da tek sıralama ile karar vermek (position bias); hakemi aynı aileden seçmek (self-preference).
- RAG'ı sadece retrieval (nDCG) veya sadece cevap doğruluğuyla ölçmek: retriever ve generator ayrı ayrı ölçülmeli.

### Endüstride

- Benchmark çalıştırma: **lm-evaluation-harness** (EleutherAI), **lighteval** (Hugging Face), OpenAI **simple-evals**; Open LLM Leaderboard bu araçlarla üretilir.
- Ürün eval'ı: kendi domain'inden **held-out** bir set + LLM-judge (rubric'li, pozisyon değiştirmeli) + periyodik insan değerlendirmesi; Chatbot Arena tarzı pairwise Elo.
- RAG için Ragas / DeepEval / TruLens; agent'lar için trajectory ve pass^k (Ünite 14).
- Türkçe projelerde TR-MMLU / TurkishMMLU (bilgi) ve TR-MTEB (embedding seçimi) birlikte kullanılır.

### Pratik

#### Araya Pratik 11: LLM Evaluation

**11-A — Kısa Hatırlatma**

- Açık uçlu generation tek accuracy ile ölçülemez.
- LLM-as-a-Judge bias, contamination ve Goodhart riski taşır.
- pass@k en az bir başarı; pass^k tüm denemelerin başarılı olmasıdır.

**Pipeline Çiz / Boşluk Doldur**

| Adım | Açıklama | Boşluk |
|---|---|---|
| 1 | Task tanımlanır | [U11-P1: ______] |
| 2 | Held-out benchmark seçilir | [U11-P2: ______] |
| 3 | Outputlar üretilir | [U11-P3: ______] |
| 4 | Metric/judge/human skorlanır | [U11-P4: ______] |
| 5 | Error analysis yapılır | [U11-P5: ______] |

Cevap Anahtarı: P1=task; P2=held-out; P3=generation; P4=scoring; P5=analysis

**11-B — Kritik Kodlar (Boşluklu)**

```python
def pass_at_k(results, k):
    # k denemede en az bir başarı var mı?
    return [U11-01: ______](results[:k])

def pass_power_k(results, k):
    # production standard: tüm denemeler başarılı mı?
    return [U11-02: ______](results[:k])

def ragas_like(answer, context, question):
    faithfulness = judge(answer, context, criterion=[U11-03: ______])
    relevance = judge(answer, question, criterion=[U11-04: ______])
    return {'faithfulness': faithfulness, 'answer_relevance': relevance}
```

Cevap Anahtarı: U11-01=any; U11-02=all; U11-03='context grounded'; U11-04='answers the question'

**11-C — Output / Davranış Tahmini**

```python
results = [False, False, True]
print(any(results))
print(all(results))
```

Cevap Anahtarı: `True`; `False`

**Kod Hatası ve Nedeni**

```python
if pass_at_k(results, 5):
    print('Production safe')
```

Cevap Anahtarı: pass@k demo için iyidir ama production safety anlamına gelmez; pass^k, failure analysis ve trajectory kontrolü gerekir.

**11-D — True / False**

| # | İfade | D/Y | Kısa Neden |
|---|---|---|---|
| 1 | LLM Evaluation konusunda pipeline sırasını bilmek kod boşluğu çözmeyi kolaylaştırır. | | |
| 2 | Açık uçlu generation tek accuracy ile ölçülemez. | | |
| 3 | LLM Evaluation için tüm detayları ezberlemek, kod davranışını anlamaktan daha önemlidir. | | |
| 4 | LLM Evaluation sorularında cevap anahtarı genellikle shape, mask, head, sampling veya güvenlik ayrımına dayanır. | | |

Cevap Anahtarı: 1) Doğru — Pipeline komşu adımlardan cevabı çıkarttırır. 2) Doğru — Bu ünite için kritik sınav bilgisidir. 3) Yanlış — Sınav kod/output/hata üzerinden kavramı yoklayabilir. 4) Doğru — CS455 kod sorularının ortak refleksi budur.

**Çoktan Seçmeli**

1. LLM Evaluation ünitesinde sınavda ilk kontrol edilmesi gereken şey hangisidir?
   - A) Sadece tanım cümlesi
   - B) Kavramın pipeline içindeki yeri
   - C) Kodun satır sayısı
   - D) Değişken isimlerinin uzunluğu

Cevap Anahtarı: B. Pipeline yeri bilinirse boşluk, hata ve output soruları daha hızlı çözülür.

**11-E — Mini Deneme (Kısa Boşluk Doldurma)**

| # | Soru / Boşluk |
|---|---|
| 1 | Açık uçlu generation tek accuracy ile ölçülemez ________. |
| 2 | LLM-as-a-Judge bias, contamination ve Goodhart riski taşır ________. |
| 3 | pass@k en az bir başarı; pass^k tüm denemelerin başarılı olmasıdır ________. |
| 4 | LLM Evaluation pipeline'ında üçüncü adım genellikle ________ olarak düşünülür. |

Cevap Anahtarı: 1) kritik ifade; 2) kritik ifade; 3) kritik ifade; 4) generation

Kendini Kontrol: Bu ünitede yanlış yaptıysan yalnızca o kavramın orijinal nottaki paragrafına geri dön; tüm konuyu baştan okuma.

### Kaynaklar

- Papineni, K., et al. (2002). *BLEU: a Method for Automatic Evaluation of Machine Translation.* ACL. [ACL Anthology P02-1040](https://aclanthology.org/P02-1040/)
- Lin, C.-Y. (2004). *ROUGE: A Package for Automatic Evaluation of Summaries.* [ACL Anthology W04-1013](https://aclanthology.org/W04-1013/)
- Zhang, T., et al. (2019). *BERTScore: Evaluating Text Generation with BERT.* ICLR 2020. [arXiv:1904.09675](https://arxiv.org/abs/1904.09675)
- Chen, M., et al. (2021). *Evaluating Large Language Models Trained on Code* (HumanEval, pass@k). [arXiv:2107.03374](https://arxiv.org/abs/2107.03374)
- Hendrycks, D., et al. (2020). *Measuring Massive Multitask Language Understanding* (MMLU). [arXiv:2009.03300](https://arxiv.org/abs/2009.03300)
- Wang, Y., et al. (2024). *MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark.* [arXiv:2406.01574](https://arxiv.org/abs/2406.01574)
- Cobbe, K., et al. (2021). *Training Verifiers to Solve Math Word Problems* (GSM8K). [arXiv:2110.14168](https://arxiv.org/abs/2110.14168)
- Hendrycks, D., et al. (2021). *Measuring Mathematical Problem Solving With the MATH Dataset.* [arXiv:2103.03874](https://arxiv.org/abs/2103.03874)
- Glazer, E., et al. (2024). *FrontierMath: A Benchmark for Evaluating Advanced Mathematical Reasoning in AI.* [arXiv:2411.04872](https://arxiv.org/abs/2411.04872)
- Phan, L., et al. (2025). *Humanity's Last Exam.* [arXiv:2501.14249](https://arxiv.org/abs/2501.14249)
- Hsieh, C.-P., et al. (2024). *RULER: What's the Real Context Size of Your Long-Context Language Models?* [arXiv:2404.06654](https://arxiv.org/abs/2404.06654)
- Kamradt, G. (2023). *Needle In A Haystack — Pressure Testing LLMs.* [GitHub](https://github.com/gkamradt/LLMTest_NeedleInAHaystack)
- Zheng, L., et al. (2023). *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena.* [arXiv:2306.05685](https://arxiv.org/abs/2306.05685)
- Yao, S., et al. (2024). *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains* (pass^k). [arXiv:2406.12045](https://arxiv.org/abs/2406.12045)
- Es, S., et al. (2023). *RAGAS: Automated Evaluation of Retrieval Augmented Generation.* [arXiv:2309.15217](https://arxiv.org/abs/2309.15217)
- Bayram, M. A., et al. (2024). *Setting Standards in Turkish NLP: TR-MMLU for Large Language Model Evaluation.* [arXiv:2501.00593](https://arxiv.org/abs/2501.00593)
- Yüksel, A., et al. (2024). *TurkishMMLU: Measuring Massive Multitask Language Understanding in Turkish.* Findings of EMNLP. [ACL Anthology 2024.findings-emnlp.413](https://aclanthology.org/2024.findings-emnlp.413/)
- Baysan, M. S., & Güngör, T. (2025). *TR-MTEB: A Comprehensive Benchmark and Embedding Model Suite for Turkish Sentence Representations.* Findings of EMNLP. [ACL Anthology 2025.findings-emnlp.471](https://aclanthology.org/2025.findings-emnlp.471/)
- Kod: [openai/human-eval](https://github.com/openai/human-eval/tree/b9453e8f1865df0a0057a1383767caa400acfbcf), [huggingface/evaluate](https://github.com/huggingface/evaluate/tree/a5db2ad54aaeadf15c7aa1f056bc6f7bbeeb7e5f), [vibrantlabsai/ragas](https://github.com/vibrantlabsai/ragas/tree/8c63f10d500c44efbf24fdb9e2920de2104c321c)
