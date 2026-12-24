---
course: NLP
course_title: "Natural Language Processing"
title: "Week 1 — Introduction to NLP, Challenges and Corpora"
language: tr
source: NLP/01_week1_intro_nlp_corpora.md
covers:
  - "NLP nedir, günlük hayatta nerede kullanılır; travel planning bot örneği."
  - "Bir cümlenin katmanları: words, morphology, part of speech, syntax, semantics."
  - "NLP neden zor: variability, ambiguity (8 tür), Zipf's Law (sparsity), robustness, context dependence, unknown representation, diverse languages."
  - "Corpus / corpora: ne işe yarar, nasıl seçilir, özellikleri, bias."
  - "NLTK ile hazır corpus'lara (Brown, Movie Reviews) erişim."
sections:
  - {line: 33, title: "What is NLP?"}
  - {line: 66, title: "Levels of structure in a sentence"}
  - {line: 86, title: "Why is NLP hard?"}
  - {line: 179, title: "Corpora"}
  - {line: 289, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 297, title: "Endüstride"}
  - {line: 303, title: "Kaynaklar"}
---

## Week 1 — Introduction to NLP, Challenges and Corpora

**Bu bölümde:**

- NLP nedir, günlük hayatta nerede kullanılır; travel planning bot örneği.
- Bir cümlenin katmanları: words, morphology, part of speech, syntax, semantics.
- NLP neden zor: variability, ambiguity (8 tür), Zipf's Law (sparsity), robustness, context dependence, unknown representation, diverse languages.
- Corpus / corpora: ne işe yarar, nasıl seçilir, özellikleri, bias.
- NLTK ile hazır corpus'lara (Brown, Movie Reviews) erişim.

### What is NLP?

- **NLP (Natural Language Processing)** provides a range of computational methods to analyze and generate languages that people use to communicate.
- **Applications of NLP:** dictionaries, sentiment analysis, internet search, speech recognition, machine translation, summarization, and chatbots like ChatGPT.
- **Popular applications using NLP:** internet browsers, YouTube, Netflix, and Twitter — probably most of the apps you use.

#### Example of an NLP application — Travel Planning Bot

Slayttaki diyalog şöyle bir sistem:

```text
System: Good morning! How can I help?
User:   Can you give me ideas for my next trip? I think it will be in summer
        and I want to stay in Türkiye.
System: Do you like swimming or hiking more?
User:   I love both actually but I like swimming more.
System: For swimming, you can choose one of the mediterranean coast cities.
        For example, Fethiye which also has nice beach trails.
```

A bot that helps you plan a vacation needs to extract several types of information from your input:

- Preferences for destination (e.g., tropical, city, countryside).
- Preferences for season or time of year (e.g., summer, winter).
- Preferences for activities (e.g., adventure, relaxation, cultural experiences).
- Trip duration (e.g., length of stay, exact travel dates).

**Challenges the system may encounter:**

- **Supporting many scenarios:** The system must handle a wide variety of user requests, each with different needs and details.
- **Understanding the user's intent accurately:** The system must correctly interpret the meaning and desires behind the user's text.
- **Managing multiple levels of structure:** Open-text NLP systems must handle complex sentence structures, nested meanings, and varied grammatical patterns without losing context.

### Levels of structure in a sentence

Örnek cümle (Ivan Titov'un örneği): *This is a simple sentence.* Slayt bu cümleyi katman katman açıyor: WORDS → MORPHOLOGY → PART OF SPEECH → SYNTAX → SEMANTICS.

![Cümlenin katmanları: words, morphology, POS tags, syntax tree ve semantics](../../../NLP/fig/nlpA_syntax_tree.png)

- **Words:** the raw tokens — *This / is / a / simple / sentence*.
- **Morphology:** Morphological analysis is shown for verbs (like "is"), which is described as "be" with additional details: **3sg** (third person singular), **present** (present tense). Adjectives and nouns, like "simple" and "sentence", are also analyzed morphologically, showing the grammatical function and features of these words.
- **Part of Speech (POS):**
    - **DT (Determiner):** "This" and "a" are determiners.
    - **VBZ (Verb, 3rd person singular present):** "is" is a verb in the present tense, 3rd person singular.
    - **JJ (Adjective):** "simple" is an adjective.
    - **NN (Noun):** "sentence" is a noun.
- **Syntax:** Syntax refers to the arrangement of words and phrases to create well-formed sentences in a language. The tree illustrates the structure of the sentence, breaking it down into its grammatical components.
    - **S:** the sentence, divided into its syntactic components.
    - **NP (Noun Phrase):** includes a noun and its modifiers (e.g., "This" and "a simple sentence").
    - **VP (Verb Phrase):** represents the verb and the components associated with it, in this case "is" + the NP "a simple sentence".
- **Semantics** is concerned with the meaning. In the figure: *simple* = "having few parts", *sentence* = "string of words satisfying the grammatical rules of a language".
- Bir sözcüğün adjective'kenki anlamı ve isimkenki anlamı farklı olabilir (aynı yazılış, farklı POS → farklı anlam).

### Why is NLP hard?

- Correctly identifying the layers of a sentence is not trivial.
- There are multiple ways to express the same thing, and a single word can have multiple meanings. This complexity makes it hard for computers to understand language. To help computers process language, we must model and structure the information.

Slaytın özet listesi (Challenges of NLP — Overview):

| # | Challenge | Tek cümleyle |
|---|-----------|--------------|
| 1 | Variability | Aynı anlam birçok farklı şekilde söylenebilir |
| 2 | Ambiguity | Aynı ifade birden fazla anlama gelebilir |
| 3 | Sparsity | Zipf's Law: az sayıda kelime veriyi domine eder, çoğu kelime nadirdir |
| 4 | Robustness | Typo, informal dil, zamanla değişen kısaltmalar |
| 5 | Context dependence | Anlam bağlama göre değişir |
| 6 | Unknown representation | Bilgiyi bilgisayarın akıl yürütebileceği şekilde temsil etmek zor |
| 7 | Diverse languages | Her dilin morfolojisi, yazı sistemi farklı |

#### Variability

A meaning can be said multiple ways.

- She took the bus.
- She came here by bus.

#### Ambiguity

A word (or a sentence) could mean multiple things. Slayttaki "took" örneği:

- She **took** the bus. — rode
- She **took** my attendance. — recorded
- She is **taken** with the cat's elegance. — fascinated

Ambiguity türleri:

| Tür | Örnek | Not |
|-----|-------|-----|
| **Homophones** | hear – here | Aynı ses, farklı kelime |
| **Word sense** | block | rock or neighbourhood |
| **Part of speech** | smell | verb or noun? |
| **Syntactic structure** | I saw a man with a telescope. | Teleskopla mı gördüm, yoksa teleskopla dolaşan adamı mı gördüm? |
| **Quantifier ambiguity** | Every student did not pass the exam. | Hiçbiri mi geçemedi, yoksa hepsi geçemedi mi (bazıları geçti)? |
| **Multiple meanings** | I saw her duck. | Onun eğildiğini mi gördüm (bir şeyden kaçınıyor), yoksa onun evcil ördeğini mi gördüm? |
| **Reference** | The girl told her mom about the fight. She was upset. | Üzgün olan kim? |
| **Discourse** | I will not cook today. Alice ordered take out. | Hangisi hangisinin nedeni? |

**Examples (sınıf içi alıştırmanın cevapları):**

- **Bank** — Word sense or part of speech: "bank" can refer to a financial institution or a riverbank (ve fiil olarak "to bank").
- **British Left Waffles on Falkland Islands** — Multiple meanings: the sentence can either mean the British left food (waffles) behind, or that the British Left (the political left) was indecisive ("waffles") about the Falkland Islands.
- **The meeting is cancelled. Nicholas is not coming to the office today.** — Discourse: it's unclear if the meeting was cancelled because Nicholas isn't coming, or Nicholas isn't coming because the meeting was cancelled, or if the two events are unrelated.
- **Duck** — Word sense or part of speech: "duck" can mean either a bird or the action of lowering one's head to avoid something.
- **John searches for a dog with a microscope.** — Syntactic structure: it's ambiguous whether John is using a microscope to search, or looking for a dog that has a microscope.

#### Zipf's Law (Sparsity)

- In NLP, **word sparsity** refers to the fact that a few frequent words (like "the", "of", "to", "and", "a") dominate the data, while there are many words that rarely show up or show up just once. This makes it hard for less common words to be learned by the system.
- Even if you add more data, these frequent words will still dominate — **adding more documents will not solve the sparsity problem.**
- However, there is a consistent pattern between a word's frequency and its rank across languages, known as **Zipf's Law** (Zipf, 1949).

$$
f \times r \approx k
$$

- $f$: frequency of the word, $r$: rank of the word (1 = en sık kelime), $k$: sabit bir sayı.
- Eşdeğer yazım: $f(r) \propto \dfrac{1}{r}$; log alınca $\log f \approx \log k - \log r$, yani log-log grafikte yaklaşık eğimi $-1$ olan bir doğru.
- Örnek: en sık kelime bir dokümanda 10000 kez geçiyorsa, 2. sıradaki kelime yaklaşık 5000 kez, 3. sıradaki yaklaşık 3333 kez geçer.

![Zipf's Law: 30 Wikipedia'nın ilk 10 milyon kelimesi için rank–frequency grafiği (log-log)](../../../NLP/fig/nlpA_zipf.png)

![Herdan/Heaps' law: corpus büyüdükçe vocabulary büyüklüğü |V| büyümeye devam ediyor (log-log)](../../../NLP/fig/nlpA_book_slp3_fig2_2.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 2.2 — [Chapter 2 "Words and Tokens" PDF](https://web.stanford.edu/~jurafsky/slp3/2.pdf)

Figürde mavi çizgi toplam kelime sayısına ($w$) karşı vocabulary büyüklüğünü gösteriyor; eğim 1'in altında ($\gamma \approx 0.44$) ama düzleşmiyor. "Daha fazla veri sparsity'yi çözmez" demek bu: her yeni metin yeni, nadir kelimeler getirmeye devam ediyor (Herdan/Heaps' law, $|V| = kN^{\beta}$).

#### Robustness

- **Challenge:** NLP systems struggle with typos, informal language, and abbreviations that change over time. For example, newer abbreviations like "ijbol" (I just burst out laughing) have replaced older ones like "rofl" (rolling on the floor laughing).
- **Cultural variations:** In Korean, people add a circle-shaped consonant (ieung, yuvarlak harf) at the end of syllables in casual texting; modern systems (slayttaki örnek: OpenAI o1) handle these types of linguistic quirks well.
- **System limitation:** Systems trained on formal, grammatical language may perform poorly on social media text, which often contains errors and informal speech.

#### Other challenges in NLP

- **Context dependence:**
    - Example: The phrase "he drew blood" has different meanings in a hospital (medical context) versus a boxing match (injury).
    - NLP challenge: Systems must interpret words based on the context they appear in, requiring complex understanding.
- **Unknown representation:**
    - Problem: Some forms of knowledge are hard to represent clearly, even for humans, making it difficult for NLP systems to process. It is not easy to represent this knowledge in a way that computers can reason.
    - NLP challenge: Handling vague or abstract concepts that don't have a well-defined structure. Örnek: "Ocakta yemek bıraktı ve ev yandı" — aradaki nedensellik (ocak açık kaldı → yangın) ve duygu (korku) cümlede yazmıyor; insan dünya bilgisinden çıkarıyor.
- **Diverse languages:**
    - Russian: presents difficulties with its complex morphological structures, requiring advanced analysis.
    - Japanese: lacks spaces between words and uses multiple writing systems (kanji, hiragana, katakana), making it harder for systems to segment and interpret.

### Corpora

#### Corpora overview

- A **corpus** (plural: **corpora**) is a collection of documents or texts that are used by NLP tools to understand and model language.
- According to dictionary.com, a corpus is "a body of utterances, as words or sentences, assumed to be representative of and used for lexical, grammatical, or other linguistic analysis."

#### How corpora are used

- Corpora are essential in understanding and modeling languages.
- Corpora can also be **labeled** with attributes like language, author, or source, and may include **annotations** by people such as sentiment, stance, or sarcasm.
- The NLTK library in Python offers a variety of corpora that can be easily accessed, providing a playground for experimenting with language data.

**Use of corpora:**

- **Training and evaluation:** Corpora are used to train machine learning systems on language data and to evaluate their performance. A carefully curated corpus helps in learning language patterns accurately.
- **Benchmarking:** Evaluating systems on the same dataset allows for reliable performance comparisons between different models.

#### Corpora selection

- The selection of corpora is crucial for the specific task you're working on.
- For sentiment analysis, a movie reviews corpus with sentiment labels (e.g., positive or negative) can be highly effective.
- For social media tasks, it doesn't make sense to use a news corpus and vice versa, as the language and style differ significantly.
- The language of the corpus also plays a vital role in the model's performance.

**Movie Reviews Corpus:** A corpus like movie reviews is often used for sentiment analysis, where texts are labeled as positive or negative based on the reviewer's sentiment about the movie (Pang, Lee & Vaithyanathan, 2002; NLTK'daki sürüm 1000 pozitif + 1000 negatif review içerir).

**Brown Corpus:** The Brown Corpus is a well-known dataset used for grammatical and lexical analysis and is labeled with part-of-speech tags. It contains a wide variety of genres, making it useful for general language processing tasks. Slayttaki örnek: *The Fulton County Grand Jury said Friday an investigation of ...* cümlesi `('The', 'AT'), ('Fulton', 'NP-TL'), ('County', 'NN-TL'), ('Grand', 'JJ-TL'), ('Jury', 'NN-TL'), ('said', 'VBD'), ...` şeklinde (kelime, tag) çiftleri olarak saklanır.

NLTK ile Brown Corpus'a erişim:

```python
>>> from nltk.corpus import brown
>>> brown.categories()
['adventure', 'belles_lettres', 'editorial', 'fiction', 'government', 'hobbies',
'humor', 'learned', 'lore', 'mystery', 'news', 'religion', 'reviews', 'romance',
'science_fiction']
>>> brown.words(categories='news')
['The', 'Fulton', 'County', 'Grand', 'Jury', 'said', ...]
>>> brown.words(fileids=['cg22'])
['Does', 'our', 'society', 'have', 'a', 'runaway', ',', ...]
>>> brown.sents(categories=['news', 'editorial', 'reviews'])
[['The', 'Fulton', 'County'...], ['The', 'jury', 'further'...], ...]
```

> Kaynak: [NLTK Book, 2. Accessing Text Corpora and Lexical Resources — 1.3 Brown Corpus](https://www.nltk.org/book/ch02.html) — Bird, Klein & Loper, *Natural Language Processing with Python* (NLTK 3)

Kelime frekanslarına bakmak (Zipf's Law'u kendi gözünle görmek için ilk adım):

```python
>>> from nltk.corpus import brown
>>> news_text = brown.words(categories='news')
>>> fdist = nltk.FreqDist(w.lower() for w in news_text)
>>> modals = ['can', 'could', 'may', 'might', 'must', 'will']
>>> for m in modals:
...     print(m + ':', fdist[m], end=' ')
...
can: 94 could: 87 may: 93 might: 38 must: 53 will: 389
```

> Kaynak: [NLTK Book, 2. Accessing Text Corpora and Lexical Resources — 1.3 Brown Corpus](https://www.nltk.org/book/ch02.html) — Bird, Klein & Loper, *Natural Language Processing with Python* (NLTK 3)

Zipf's Law'u kendi corpus'unda kontrol etmek için küçük bir ek:

```python
import nltk
from nltk.corpus import brown

fdist = nltk.FreqDist(w.lower() for w in brown.words() if w.isalpha())
for rank, (word, freq) in enumerate(fdist.most_common(10), start=1):
    # Zipf doğruysa rank * freq kabaca sabit kalır
    print(rank, word, freq, rank * freq)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

#### Corpora characteristics

Corpora features will change depending on some factors:

- **Who collected the data, and for what purpose?** The source of the data impacts its reliability and bias. For example:
    - Researchers from the US collecting data for medical purposes.
    - Novels from Türkiye used for linguistic research.
    - Biomedical companies collecting data for bacterial classification.
- **How was the data collected?** The method affects the data's format and quality:
    - Web scraping.
    - Scanning documents.
    - Surveys.
- **When was the data collected?** Data age matters, as older datasets may not reflect current trends or language use.
- **Who labeled the data?** — annotator bias: language proficiency, nationality, occupation.
- **What is the language of the data?** Turkish, English, Russian, Japanese, ...
- **What is the domain of the data?** Health, politics, hobbies, news, ...
- **Can we use and distribute the data?** Was the collection ethical? Can we use and distribute the results freely?

Bu soruların hepsini sistematik olarak belgelemek için önerilen format: **Datasheets for Datasets** (Gebru et al., 2021) — slaytın "further resources" kısmında da var.

#### Corpora bias

- **Bias introduction:** Understanding the collection method and purpose helps identify potential biases in the dataset.
    - Example: A biomedical dataset built only from the test results of one population — ages 18–25 in the US — would not generalize well to another population, e.g. people over 60 in Türkiye.
    - Those who collect and annotate the data bring their own biases, such as nationality or occupation, into the process.
- **Outdated data:** A corpus collected in the 1980s may not represent current language usage or societal norms.
- Sonuç: corpora curation and selection is an important problem.

#### Bias in NLP

An example of bias in NLP can be seen in translations, where stereotypical assumptions are made about gender roles in professions. Turkish has a single gender-neutral third-person pronoun ("o"), so when translating **from Turkish to English** the system has to pick a gender: "O bir doktor" becomes "He is a doctor", while "O bir hemşire" tends to become "She is a nurse". Kaynak cümlede cinsiyet bilgisi yok; model bunu eğitim verisindeki stereotipten "uyduruyor".

![Çeviride gender bias: "O bir doktor" → "He is a doctor"](../../../NLP/fig/nlpA_translate_bias.png)

### Sık yapılan hatalar / sınav tuzakları

- **Variability ≠ ambiguity.** Variability: bir anlam → birçok ifade. Ambiguity: bir ifade → birçok anlam.
- "I saw a man with a telescope" **syntactic** ambiguity'dir (PP attachment), "I saw her duck" ise slaytta **multiple meanings** olarak etiketleniyor (duck: isim/fiil) — sınavda türü slayttaki listeye göre seç.
- "Daha çok veri toplarsak sparsity biter" yanlış: Zipf's Law gereği yeni veri de aynı dağılımı izler; yeni nadir kelimeler gelir.
- Zipf's Law frekans ile **rank** arasındadır (frekans ile kelime uzunluğu arasında değil).
- Corpus = sadece metin değildir; label/annotation ve metadata (kim, ne zaman, nasıl topladı) corpus'un parçasıdır ve bias kaynağıdır.

### Endüstride

- Hazır corpus/dataset kaynakları: [NLTK data](https://www.nltk.org/nltk_data/), Hugging Face Datasets Hub, Universal Dependencies treebank'leri.
- Bir dataset'i kullanmadan önce lisansına ve "datasheet / dataset card"ına bakılır: kim topladı, hangi dönem, hangi popülasyon, hangi dil varyantı.
- Üretimdeki modelin gördüğü veri (ör. sosyal medya) ile eğitim corpus'u (ör. haber) farklıysa performans düşer (domain shift); bu yüzden "in-domain" veriyle evaluation set kurmak standart pratiktir.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft, online manuscript released August 19, 2026). Chapter 1 "Introduction", Chapter 2 "Words and Tokens". <https://web.stanford.edu/~jurafsky/slp3/>
- Bird, S., Klein, E. & Loper, E. *Natural Language Processing with Python*, Chapter 2 "Accessing Text Corpora and Lexical Resources". <https://www.nltk.org/book/ch02.html>
- Zipf, G. K. (1949). *Human Behavior and the Principle of Least Effort*. Addison-Wesley. (Açık erişim linki yok.)
- Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé III, H. & Crawford, K. (2021). Datasheets for Datasets. *Communications of the ACM* 64(12). arXiv: <https://arxiv.org/abs/1803.09010>
- Pang, B., Lee, L. & Vaithyanathan, S. (2002). Thumbs up? Sentiment Classification using Machine Learning Techniques. *EMNLP 2002*. <https://aclanthology.org/W02-1011/>
- Francis, W. N. & Kučera, H. (1979). *Brown Corpus Manual*. Brown University. (Corpus'a NLTK üzerinden erişilir: <https://www.nltk.org/book/ch02.html>)
