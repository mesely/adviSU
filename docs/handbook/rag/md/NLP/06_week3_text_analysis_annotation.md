---
course: NLP
course_title: "Natural Language Processing"
title: "Week 3 — Text Analysis Pipeline, Sentiment Lexicons and Annotation"
language: tr
source: NLP/06_week3_text_analysis_annotation.md
covers:
  - "Text analysis pipeline: dataset → pre-processing → feature extraction → classification → evaluation."
  - "Sentiment analysis örneği: input, output, karar algoritması ve evaluation seçimleri."
  - "Sentiment lexicon ile basit (ve weighted) sentiment tahmini; basit saymanın dezavantajları."
  - "Annotation: gold standard label, sarcasm annotation oyunu, annotation guideline'ları."
  - "Inter-annotator agreement (yüzde uyum, Cohen's kappa) ve crowdsourcing."
sections:
  - {line: 39, title: "Text Analysis Pipeline"}
  - {line: 62, title: "Sentiment Analysis Example"}
  - {line: 94, title: "Sentiment Lexicons"}
  - {line: 121, title: "Sentiment Prediction"}
  - {line: 206, title: "Simple counting disadvantages"}
  - {line: 220, title: "Annotation"}
  - {line: 277, title: "Inter-Annotator Agreement"}
  - {line: 316, title: "Where to find annotators?"}
  - {line: 332, title: "Next steps on analysis"}
  - {line: 341, title: "Learning goals (Week 3) — revisited"}
  - {line: 349, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 357, title: "Endüstride"}
  - {line: 364, title: "Kaynaklar"}
---

## Week 3 — Text Analysis Pipeline, Sentiment Lexicons and Annotation

**Bu bölümde:**

- Text analysis pipeline: dataset → pre-processing → feature extraction → classification → evaluation.
- Sentiment analysis örneği: input, output, karar algoritması ve evaluation seçimleri.
- Sentiment lexicon ile basit (ve weighted) sentiment tahmini; basit saymanın dezavantajları.
- Annotation: gold standard label, sarcasm annotation oyunu, annotation guideline'ları.
- Inter-annotator agreement (yüzde uyum, Cohen's kappa) ve crowdsourcing.

### Text Analysis Pipeline

İlk hafta corpus'ları istatistiksel olarak analiz eden örnekler gördük. NLP'yi metinleri belirli görevler için analiz etmek ve sınıflandırmak için kullanırız. Steps of analysis:

- **Dataset selection and exploration (Week 1):**
    - The first step is choosing an appropriate dataset for the task.
    - Exploration helps understand the structure and features of the data — word frequency distributions, tokenization, visualizations.
- **Text pre-processing (Week 1–2):** cleaning and normalizing the text:
    - **Tokenization:** splitting text into words or phrases.
    - **Normalization:** removing special characters, handling punctuation, lowercasing.
    - **Stopword removal:** removing insignificant words like "the" or "a".
    - **Stemming or lemmatization:** reducing words to their base or root forms.
- **Feature extraction (Week 4–5):**
    - Once the text is clean, relevant features are extracted for ML models.
    - Text is transformed into numerical representations (bag-of-words counts, TF-IDF, word embeddings).
    - Features are vectors or matrices that capture the essence of the text.
- **Classification (Week 5):** ML models are trained to classify the text based on the extracted features — Naive Bayes, Logistic Regression, SVM, deep learning models depending on complexity.
- **Evaluation (Week 5):** Compare the model's predictions to the true labels on annotated data. Common metrics: accuracy, precision, recall, F1.
- **How to train and evaluate — using annotations and labels (Week 3):**
    - The dataset is typically divided into training and test sets.
    - **Annotations** are the labels used for training (e.g. positive or negative sentiment for a sentence).
    - Evaluation checks that the model learns from the labeled data correctly and generalizes to new data.

### Sentiment Analysis Example

**Goal:** predict whether an opinion expressed in a text is **positive or negative**. Domains: movie reviews, product reviews, opinions about political figures.

#### A lot of decisions for the development

- **What is the input data?**
    - Sentence-level: individual sentences.
    - Full review: the entire review text.
    - Meta-data: star ratings or other user information.
    - Örn. bir Amazon review dataset'inde: cümlenin kendisi, yıldız puanı, ya da kullanıcı verisi (bu kullanıcı her ürüne düşük puan mı veriyor?).
- **Possible outputs:** positive / negative, or number of stars (1 to 5) representing levels of satisfaction.
- **Decision algorithm:**
    - Summing sentiment scores — dictionary-based approach: each word has a positive or negative score, we sum them.
    - Supervised learning with labels — train a model on data where the correct sentiment is known.
- **Evaluation method:** e.g. **accuracy**:

$$
\text{Accuracy} = \frac{\#\,\text{correct predictions}}{\#\,\text{total predictions}}
$$

- Hangi veriyi kullandığın (sadece metin mi, yıldız + kullanıcı davranışı da mı?) analizin karmaşıklığını ve doğruluğunu etkiler.

#### Decisions (derste seçilen kurulum)

| Karar | Seçim |
|---|---|
| Input | Full-text only data (yıldız puanı yok) |
| Output | + or − |
| Algorithm | Dictionary-based sentiment score calculation |
| Evaluation | Accuracy = # correct / # total |

### Sentiment Lexicons

- **Lexicon:** "(a list of) all the words used in a particular language or subject, or a dictionary" — Cambridge Dictionary.
- **Sentiment lexicon:** a list of positive and negative words, used to determine the sentiment of a text.

Key steps in using a sentiment lexicon:

- **Tokenization:** the text is split into tokens.
- **Sentiment scoring:** each token is checked against the lexicon.
    - If it is in the positive list → positive score increases.
    - If it is in the negative list → negative score increases.
- **Overall sentiment:** determined by the balance of positive and negative words.

Örnek lexicon: positive = {happy, excellent, fantastic}, negative = {sad, terrible, awful}. "This product is **fantastic** but the delivery was **terrible**" → 1 pozitif, 1 negatif kelime; skor 0 (nötr) çıkar.

**Importance of lexicons:**

- Automated sentiment analysis uses lexicons to provide initial sentiment scores before more complex ML models or human analysis.
- Lexicons are **domain-specific** and can be adapted to tasks: "unpredictable" bir film review'unda pozitif (unpredictable plot), bir araba review'unda negatif (unpredictable steering) olabilir.
- Yaygın İngilizce lexicon'lar: Hu & Liu (2004) opinion lexicon (~6800 kelime, NLTK'da `opinion_lexicon`), MPQA subjectivity lexicon, VADER (Hutto & Gilbert, 2014; weighted, sosyal medyaya göre ayarlı).

![General Inquirer, MPQA ve Hu & Liu lexicon'larında tutarlı biçimde pozitif ve negatif etiketlenmiş örnek kelimeler](../../../NLP/fig/nlpA_book_slp3_fig23_3.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 23.3 — [Chapter 23 "Lexicons for Sentiment, Affect, and Connotation" PDF](https://web.stanford.edu/~jurafsky/slp3/23.pdf)

Figür bir sentiment lexicon'un içinin neye benzediğini gösteriyor: üç farklı lexicon'un hepsinde aynı yönde etiketlenmiş kelimeler (*excellent*, *happy* pozitif; *awful*, *terrible* negatif). Basit counting yönteminde metindeki token'lar tam olarak bu listelerle karşılaştırılıyor.

### Sentiment Prediction

**Simple:**

$$
\text{score}(d) = \#\,\text{positive words in } d - \#\,\text{negative words in } d
$$

- score > 0 → positive, score < 0 → negative (0 → nötr ya da karar verilemedi).

**Weighted sentiment:** Some words are stronger in sentiment than others:

- **Extremely – Fairly** (intensifier/modifier: "extremely great" > "fairly good"),
- **Great – Good**,
- **Disgusting – Unpleasant**.

Bu yüzden weighted scores gerekebilir: her kelimeye bir ağırlık $w(t)$ verilir ve

$$
\text{score}(d) = \sum_{t \in d} w(t)
$$

- $w(t) > 0$ pozitif, $w(t) < 0$ negatif kelime; $|w(t)|$ duygunun şiddeti; lexicon'da olmayan kelime için $w(t) = 0$.
- Context matters: aynı kelimenin şiddeti bağlama göre değişebilir. Ağırlığa göre tek bir güçlü negatif kelime ("disgusting") cümleyi negatife çekmeye yetebilir.

Basit sayma ile lexicon tabanlı bir analizör (NLTK'daki Hu & Liu lexicon'u):

```python
import nltk
from nltk.corpus import opinion_lexicon

# nltk.download("opinion_lexicon"); nltk.download("punkt_tab")
pos = set(opinion_lexicon.positive())
neg = set(opinion_lexicon.negative())

def lexicon_sentiment(text):
    tokens = [t.lower() for t in nltk.word_tokenize(text)]
    score = sum(t in pos for t in tokens) - sum(t in neg for t in tokens)
    return "+" if score > 0 else "-" if score < 0 else "0"

print(lexicon_sentiment("This product is fantastic but the delivery was terrible"))  # 0
print(lexicon_sentiment("Oh great, another delay!"))   # + (sarcasm'ı kaçırır)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (lexicon: [NLTK corpora — opinion_lexicon](https://www.nltk.org/nltk_data/)). "delay" lexicon'da negatif değilse ikinci örnek + çıkar; sonuç lexicon içeriğine bağlıdır.

Weighted + kurallı bir lexicon: **VADER**. Booster kelimeleri ("very"), büyük harf vurgusunu, ünlemi, negation'ı ve emoticon'ları hesaba katar (aşağıda NLTK HOWTO'daki örneklerin bir kısmı):

```python
>>> from nltk.sentiment.vader import SentimentIntensityAnalyzer
>>> sentences = ["VADER is smart, handsome, and funny.", # positive sentence example
...    "VADER is very smart, handsome, and funny.",  # booster words handled correctly (sentiment intensity adjusted)
...    "VADER is VERY SMART, handsome, and FUNNY.",  # emphasis for ALLCAPS handled
...    "The book was kind of good.", # qualified positive sentence is handled correctly (intensity adjusted)
...    "At least it isn't a horrible book.", # negated negative sentence with contraction
...    ":) and :D",     # emoticons handled
...    "Today sux",     #  negative slang handled
... ]
>>> for sentence in sentences:
...     sid = SentimentIntensityAnalyzer()
...     print(sentence)
...     ss = sid.polarity_scores(sentence)
...     for k in sorted(ss):
...         print('{0}: {1}, '.format(k, ss[k]), end='')
...     print()
VADER is smart, handsome, and funny.
compound: 0.8316, neg: 0.0, neu: 0.254, pos: 0.746,
VADER is very smart, handsome, and funny.
compound: 0.8545, neg: 0.0, neu: 0.299, pos: 0.701,
VADER is VERY SMART, handsome, and FUNNY.
compound: 0.9227, neg: 0.0, neu: 0.246, pos: 0.754,
The book was kind of good.
compound: 0.3832, neg: 0.0, neu: 0.657, pos: 0.343,
At least it isn't a horrible book.
compound: 0.431, neg: 0.0, neu: 0.637, pos: 0.363,
:) and :D
compound: 0.7925, neg: 0.0, neu: 0.124, pos: 0.876,
Today sux
compound: -0.3612, neg: 0.714, neu: 0.286, pos: 0.0,
```

> Kaynak: [NLTK HOWTO — Sentiment Analysis (VADER)](https://www.nltk.org/howto/sentiment.html) — NLTK 3; cümle listesi kısaltılarak uyarlanmıştır (çıktılar sayfadakiyle aynı)

- "very" ve büyük harf skoru artırıyor (weighted sentiment), "kind of" azaltıyor, "isn't a horrible" negation'ı pozitife çeviriyor.

### Simple counting disadvantages

- **Sarcasm!** Positive words used in a negative context: "Oh great, another delay!" negatif bir cümle ama "great" pozitif kelime. Pozitif kelimelerin gerçekten pozitif kullanılıp kullanılmadığını anlamak kolay değil.
- **Negation:** "not great?" — negation reverses the meaning; simple counting ignores it.
- **The text might not reflect the opinion of the author but others:** "Critics called it a masterpiece, but..." — metin yazarın değil başkalarının görüşünü aktarıyor olabilir.
- **Movie reviews — explaining the character but not the opinion:** Review plot'u veya karakterin davranışlarını anlatırken ("the villain is cruel and evil") yazarın filmi beğenip beğenmediğini söylemeyebilir.
- **Instead of counting tokens, labels could be used for training:** Labeled data ile model eğitmek sarcasm, negation gibi karmaşık pattern'leri örneklerden öğrenmeyi sağlar → bu da bizi **annotation**'a götürür.

![Pang et al. (2002): iki kişinin elle seçtiği pozitif/negatif kelime listeleriyle yapılan counting baseline'ı — %58 ve %64 accuracy, çok sayıda beraberlik (ties)](../../../NLP/fig/nlpA_paper_pang2002_fig1.png)

> Figür: Pang, Lee & Vaithyanathan (2002), *Thumbs up? Sentiment Classification using Machine Learning Techniques*, Figure 1 — [ACL Anthology W02-1011](https://aclanthology.org/W02-1011/)

Bu deney basit counting'in sınırını sayıyla gösteriyor: 700 pozitif + 700 negatif film yorumunda, insanların "sezgisel olarak" seçtiği kelime listeleri sadece %58–64 accuracy veriyor ve dokümanların %39–75'inde pozitif/negatif sayıları eşit çıkıyor (Ties sütunu). Aynı paper'da labeled data ile eğitilen NB/MaxEnt/SVM yaklaşık %77–83 accuracy'ye çıkıyor (Week 5).

### Annotation

**Annotation** = assigning labels to data. These labels act as a **gold standard** to train and evaluate classifiers / ML systems.

- **Gold standard labels:** manually given labels used to train and measure classifiers. Examples:
    - movie reviews — positive, negative,
    - sarcasm detection — sarcastic, not sarcastic,
    - news labels — health, sports, entertainment, ...
- **Classification type:**
    - **Binary classification:** two labels (positive/negative, sarcastic/not sarcastic).
    - **Multi-class classification:** more than two labels (health, sports, entertainment).
- Key decision: binary mi multi-class mı olacağı verinin doğasına ve tanımladığın label'lara bağlı.

#### Play annotator — sarcasm

**Sarcasm:** "the use of remarks that clearly mean the opposite of what they say, made in order to hurt someone's feelings or to criticize something in a humorous way." — Cambridge Dictionary

Task: annotate each sentence as sarcastic or not-sarcastic.

| Sentence | Annotation | Gerekçe |
|---|---|---|
| Really, Sherlock? No! You are clever. | Sarcastic | Söylediğinin tersini kastediyor; karşısındakinin bariz bir şeyi söylemesiyle alay ediyor |
| I'm glad we're having a rehearsal dinner. I rarely practice my meals before I eat. | Sarcastic | "Yemeğin provası" absürt; espriyle eleştiri |
| You look really nice today! | Context-dependent | Ses tonu ve bağlama göre hem samimi hem sarcastic olabilir |
| I am glad I had my coffee for today. | Not sarcastic | Ek bağlam yoksa samimi bir memnuniyet ifadesi |
| I like chocolates. | Not sarcastic | Düz, sarcasm içermeyen bir ifade |

Bu alıştırmanın asıl dersi: sınıfta herkes aynı etiketi vermiyor → label'lar subjektif olabilir.

#### Annotators

- **Gold ≠ perfect:** gold standard labels are not necessarily perfect.
- **Human error:** people can label incorrectly.
- **Subjectivity:** some labels are subjective or ambiguous — sarcasm, hate speech, emotion.
- **Bias:** people bring their biases (kültür, milliyet, meslek, kişisel görüş). Özellikle hate speech detection'da annotator'ın bakış açısı etiketi değiştirir.

Bu yüzden insan annotator'larla etiketleme, modelin performansını doğrudan etkileyen bir zorluktur.

#### Annotation guidelines

- **Follow a guideline to have reliable annotations:** a clear guideline makes all annotators label consistently.
- **Created iteratively, documenting steps:** guideline, örnekler etiketlendikçe ve belirsiz durumlar ortaya çıktıkça güncellenir.
- **Common understanding** by the annotators and the people who use the annotated dataset — dataset'i kullanan kişi de etiketin ne anlama geldiğini bilmeli.
- **Penn Treebank POS guidelines:** 3 pages only on adjectives vs verbs — guideline'ların ne kadar ayrıntılı olabileceğinin örneği (Santorini, 1990).
- **Discussion:** annotator'lar belirsiz vakaları tartışarak uzlaşıya varabilir.

#### It is human to err

Even with perfect guidelines there can be incorrect labels:

- hitting the wrong button,
- not reading fully,
- getting distracted by other things,
- cases that were not covered in the guidelines (bunlar tespit edilip guideline güncellenir).

**How can we measure the quality of annotations?** → inter-annotator agreement.

### Inter-Annotator Agreement

- **Have multiple people label the same data.**
- **Compare the labels — percentage of agreement** (observed agreement):

$$
p_o = \frac{\#\,\text{items both annotators labeled the same}}{\#\,\text{items}}
$$

- Ideally 100% of the labels would be agreed by all; not commonly the case.
- **Different tasks have different thresholds** for acceptable agreement. Derste verilen örnek: sarcasm detection gibi zor/subjektif bir görevde ~%50 kabul edilebilirken, daha basit sentiment label'larında ~%95 gibi yüksek bir uyum beklenebilir. (Kesin evrensel eşik yok; bunlar sınıf içi örnek değerler.)
- **If the agreement is low**, reinspect the data and iterate on the guideline — disagreement'ları incele, guideline'ı düzelt, eşiğe ulaşana kadar tekrarla.
- **The human agreement rate is used as a benchmark** for algorithm performance: insanların %80 uyuştuğu bir görevde %95 accuracy bekleme. (Notta: bazı LLM'ler belirli görevlerde insan uyum oranını geçebiliyor.)

#### Chance-corrected agreement: Cohen's kappa

Yüzde uyumun bir sorunu var: iki annotator tamamen rastgele etiketlese bile bir miktar uyuşurlar (özellikle bir sınıf çok baskınsa). **Cohen's kappa** bunu düzeltir (Cohen, 1960):

$$
\kappa = \frac{p_o - p_e}{1 - p_e}
$$

- $p_o$: observed agreement (yukarıdaki yüzde),
- $p_e$: expected agreement by chance — her sınıf $k$ için iki annotator'ın o sınıfı seçme oranlarının çarpımlarının toplamı: $p_e = \sum_k p_{1,k}\, p_{2,k}$,
- $\kappa = 1$: tam uyum, $\kappa = 0$: şans seviyesi, $\kappa < 0$: şanstan kötü.
- İkiden fazla annotator için Fleiss' kappa veya Krippendorff's alpha kullanılır.

```python
>>> from sklearn.metrics import cohen_kappa_score
>>> y1 = ["negative", "positive", "negative", "neutral", "positive"]
>>> y2 = ["negative", "positive", "negative", "neutral", "negative"]
>>> cohen_kappa_score(y1, y2)
0.6875
```

> Kaynak: [sklearn.metrics.cohen_kappa_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html) — scikit-learn 1.10.0

Elle kontrol: 5 örnekten 4'ünde uyum → $p_o = 0.8$. Annotator 1: neg 2, pos 2, neu 1; annotator 2: neg 3, pos 1, neu 1 → $p_e = (2\cdot 3 + 2\cdot 1 + 1\cdot 1)/25 = 0.36$. $\kappa = (0.8 - 0.36)/(1 - 0.36) = 0.6875$. Yüzde uyum %80 görünüyor ama şans düzeltmesiyle 0.69.

### Where to find annotators?

- **Small datasets:** annotated by a few people.
- **Large datasets:** not feasible to annotate everything with the same people → **crowdsourcing!**

#### Crowdsourcing

- Using the **wisdom of the crowd**.
- Platforms like **Amazon Mechanical Turk**, **Prolific** (Prolific Academic) to recruit people.
- Easier to find people to annotate, but they might need more training to ensure quality.
- **Quality control:**
    - **5+ annotators** for each data point (sonra majority vote ile tek label).
    - **Test data with known labels** (gold questions) — reject people who consistently fail them.
    - **Attention checks** — derste verilen örnek: 2'den fazla attention check'i geçemeyenler çıkarılır.
- **Cost:** It might be really expensive to achieve quality labels (çok sayıda annotator × kalite kontrol).

### Next steps on analysis

- Once we have data and labels:
    - **extract features** from the data,
    - **train systems** with the given labels,
    - **test systems** on unseen data.
- When we do not have labels, **unsupervised learning** could be used (ileride).
- Language models and feature extraction — next weeks; classification — Week 5.

### Learning goals (Week 3) — revisited

1. **Describe edit distance and its uses** — spellchecking, bioinformatics, speech recognition.
2. **Apply the edit distance algorithm** — Levenshtein distance, DP tablosu.
3. **Describe the text analysis process** — dataset selection, pre-processing, feature extraction, classification, evaluation.
4. **Develop a simple sentiment analyzer** — lexicon-based scoring ya da label'lı veriyle ML.
5. **Describe data annotation** — neden önemli, nasıl yapılır, kalitesi nasıl ölçülür ve iyileştirilir.

### Sık yapılan hatalar / sınav tuzakları

- "Gold standard = doğru cevap" değildir; insan hatası, subjektiflik ve bias içerir.
- Yüzde uyum şans uyumunu düzeltmez; dengesiz sınıflarda yanıltıcı derecede yüksek çıkar. Kappa'yı bil.
- Lexicon tabanlı sayma negation ("not great"), sarcasm ve "başkasının görüşünü aktarma" durumlarında başarısız olur.
- Lexicon'lar domain-specific: genel amaçlı bir lexicon finans metninde ("liability", "share") yanlış sinyal verebilir.
- Accuracy dengesiz veride yanıltıcıdır (Week 5'te precision/recall/F1 ile ayrıntılı).

### Endüstride

- **Annotation araçları:** Label Studio, Prodigy (spaCy ekibinden), doccano, Argilla; büyük ölçek için Amazon SageMaker Ground Truth, Scale AI.
- **Crowdsourcing:** Prolific (akademik), Amazon Mechanical Turk; kalite için gold question, attention check, majority vote / Dawid-Skene gibi label aggregation yöntemleri.
- **LLM-as-annotator:** Günümüzde ilk etiketleri bir LLM'e attırıp insanlara sadece doğrulatmak (human-in-the-loop) yaygın; yine de insan-LLM uyumu kappa ile ölçülür.
- **Sentiment:** hızlı baseline için VADER / lexicon; üretimde fine-tuned transformer sınıflandırıcılar (Hugging Face `pipeline("sentiment-analysis")`).

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft). Chapter 2; sentiment ve lexicon'lar için "Lexicons for Sentiment, Affect, and Connotation" bölümü. <https://web.stanford.edu/~jurafsky/slp3/>
- Pang, B., Lee, L. & Vaithyanathan, S. (2002). Thumbs up? Sentiment Classification using Machine Learning Techniques. *EMNLP 2002*. <https://aclanthology.org/W02-1011/>
- Hu, M. & Liu, B. (2004). Mining and Summarizing Customer Reviews. *KDD 2004*. <https://doi.org/10.1145/1014052.1014073>
- Hutto, C. & Gilbert, E. (2014). VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text. *ICWSM 2014*. <https://doi.org/10.1609/icwsm.v8i1.14550>
- Cohen, J. (1960). A Coefficient of Agreement for Nominal Scales. *Educational and Psychological Measurement* 20(1), 37–46. <https://doi.org/10.1177/001316446002000104>
- Artstein, R. & Poesio, M. (2008). Inter-Coder Agreement for Computational Linguistics. *Computational Linguistics* 34(4). <https://aclanthology.org/J08-4004/>
- Santorini, B. (1990). *Part-of-Speech Tagging Guidelines for the Penn Treebank Project*. Technical report MS-CIS-90-47, University of Pennsylvania. <https://repository.upenn.edu/handle/20.500.14332/7512>
- Snow, R., O'Connor, B., Jurafsky, D. & Ng, A. (2008). Cheap and Fast — But is it Good? Evaluating Non-Expert Annotations for Natural Language Tasks. *EMNLP 2008*. <https://aclanthology.org/D08-1027/>
- Sarcasm örnekleri: <https://www.yourdictionary.com/articles/examples-sarcasm-meaning-types>
