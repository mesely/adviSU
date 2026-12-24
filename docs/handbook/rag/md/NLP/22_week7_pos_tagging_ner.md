---
course: NLP
course_title: "Natural Language Processing"
title: "Week 7 (devam) — Part-of-Speech Tagging and Named Entity Recognition"
language: tr
source: NLP/22_week7_pos_tagging_ner.md
covers:
  - "POS tag nedir; open vs closed class kelimeler; Universal Dependencies tagset."
  - "POS tagging'in kullanım alanları, sequence labeling olarak tanımı, bilgi kaynakları ve standart algoritmalar."
  - "Zorluklar (ambiguity, *back* örneği), İngilizce performans (%97, %92 baseline) ve Türkçe POS tagging."
  - "NER: tag türleri, kullanım alanları, algoritmalar, segmentation ve type ambiguity."
  - "BIO / IO / BIOES tagging, Türkçe NER; NLTK, spaCy, sklearn-crfsuite ve Hugging Face ile kod."
sections:
  - {line: 39, title: "Part-of-Speech Tagging (POS)"}
  - {line: 114, title: "How to tag POS?"}
  - {line: 148, title: "Challenges with POS Tagging"}
  - {line: 220, title: "Turkish POS Tagging"}
  - {line: 235, title: "Named Entity Recognition (NER)"}
  - {line: 284, title: "BIO Tagging"}
  - {line: 316, title: "Turkish NER"}
  - {line: 337, title: "NER in code"}
  - {line: 442, title: "Summary (Week 7)"}
  - {line: 449, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 459, title: "Endüstride"}
  - {line: 467, title: "Pratik"}
  - {line: 491, title: "Kaynaklar"}
---

## Week 7 (devam) — Part-of-Speech Tagging and Named Entity Recognition

**Bu bölümde:**

- POS tag nedir; open vs closed class kelimeler; Universal Dependencies tagset.
- POS tagging'in kullanım alanları, sequence labeling olarak tanımı, bilgi kaynakları ve standart algoritmalar.
- Zorluklar (ambiguity, *back* örneği), İngilizce performans (%97, %92 baseline) ve Türkçe POS tagging.
- NER: tag türleri, kullanım alanları, algoritmalar, segmentation ve type ambiguity.
- BIO / IO / BIOES tagging, Türkçe NER; NLTK, spaCy, sklearn-crfsuite ve Hugging Face ile kod.

### Part-of-Speech Tagging (POS)

#### Historical background

- People have been dividing words into grammatical categories since at least the **5th century BCE**.
- The **8 parts of speech** are attributed to **Dionysius Thrax of Alexandria** (c. 1st century BCE / late 2nd century BCE): noun, verb, pronoun, preposition, adverb, conjunction, participle, article.
- These categories are still used and relevant in linguistics — and as a result in NLP.

#### What are part-of-speech tags?

- **Definition:** tags that specify the grammatical category of a given word in a sentence.
- Example: *The red fox jumps over the blue fence.*
    - *The/DET red/ADJ fox/NN jumps/VBZ over/IN the/DET blue/ADJ fence/NN.*
- Common tags in this example:
    - **DET:** determiner (*the*)
    - **ADJ:** adjective (*red, blue*)
    - **NN:** noun (*fox, fence*)
    - **VBZ:** verb, 3rd person singular present (*jumps*)
    - **IN:** preposition (*over*)
- Başka örnek: *This/DET is/VBZ a/DET simple/ADJ sentence/NN.* (Week 1'deki cümle.)
- Not: Slaytlar burada iki tagset'i karıştırıyor — DET/ADJ Universal Dependencies tag'leri, NN/VBZ/IN ise Penn Treebank tag'leri. Gerçek sistemler birini seçer (Penn: *The/DT red/JJ fox/NN jumps/VBZ over/IN the/DT blue/JJ fence/NN*).

#### Two classes of words: open and closed

![Open class (content) ve closed class (function) kelime kategorileri](../../../NLP/fig/nlpB_open_closed_class.png)

- **Closed class words:**
    - Relatively fixed membership — rarely changes.
    - Usually **function words**: short, frequent words that serve grammatical purposes rather than carrying meaning.
    - Determiners (*the, a, an, some*), pronouns (*he, she, they, its*), prepositions (*on, over, under, near, to, with*), conjunctions (*and, or*), auxiliaries (*can, had*), particles (*off, up*).
    - You can't easily add new words here — you won't invent a new pronoun tomorrow.
- **Open class words:**
    - Usually **content words** that carry meaning: nouns (proper: *Janet, Italy*; common: *cat, mango*), verbs (*eat, went*), adjectives (*old, green, tasty*), adverbs (*slowly, yesterday*), interjections (*ow, hello*).
    - New nouns and verbs can be added easily: *iPhone* (noun), *to fax*, *to google* (verbs).

#### "Universal Dependencies" tagset (Nivre et al., 2016)

| | Tag | Description | Example |
|---|---|---|---|
| Open | ADJ | Adjective: noun modifiers describing properties | *red, young, awesome* |
| Open | ADV | Adverb: verb modifiers of time, place, manner | *very, slowly, home, yesterday* |
| Open | NOUN | Words for persons, places, things, etc. | *algorithm, cat, mango, beauty* |
| Open | VERB | Words for actions and processes | *draw, provide, go* |
| Open | PROPN | Proper noun: name of a person, organization, place, etc. | *Regina, IBM, Colorado* |
| Open | INTJ | Interjection: exclamation, greeting, yes/no response | *oh, um, yes, hello* |
| Closed | ADP | Adposition (preposition/postposition): spatial, temporal or other relation of a noun | *in, on, by, under* |
| Closed | AUX | Auxiliary: helping verb marking tense, aspect, mood | *can, may, should, are* |
| Closed | CCONJ | Coordinating conjunction: joins two phrases/clauses | *and, or, but* |
| Closed | DET | Determiner: marks noun phrase properties | *a, an, the, this* |
| Closed | NUM | Numeral | *one, two, first, second* |
| Closed | PART | Particle: a preposition-like form used together with a verb | *up, down, on, off, in, out, at, by* |
| Closed | PRON | Pronoun: a shorthand for referring to an entity or event | *she, who, I, others* |
| Closed | SCONJ | Subordinating conjunction: joins a main clause with a subordinate clause | *that, which* |
| Other | PUNCT | Punctuation | *; , ()* |
| Other | SYM | Symbols like $ or emoji | *$, %* |
| Other | X | Other | *asdf, qwfg* |

#### Why are POS tags useful?

- **Initial step in most syntactic analysis:** identifying nouns and verbs helps find subject–verb–object relations (full parsing'i Week 9'da göreceğiz).
- **Helps semantic analysis:** knowing the category helps the meaning — *bank* as a noun (*river bank*) vs. a verb (*to bank on*).
- **Helps text classification:** e.g., looking only at adjectives (*good, terrible*) helps sentiment analysis.
- **Simpler and faster than full parsing**, and gives enough information for many tasks.

#### Some useful applications

POS tagging identifies key elements of a sentence by their grammatical role:

- **Text summarization:** important nouns (key topics) and verbs (main actions).
- **Machine translation:** matching grammatical structure between source and target (*She runs* → subject + verb).
- **Question answering:** locate the main subject/predicate; *Who won the match?* asks for a noun (person).
- **Speech recognition:** predict likely grammatical sequences — *I want to ...* is likely followed by a verb.
- **Text-to-speech:** *REFuse* (noun, trash) vs *reFUSE* (verb) — telaffuz için POS bilmek gerekir.
- **In your projects:** adjectives/adverbs for sentiment or tone; nouns/verbs for information extraction; domain-specific tagging (technical terms in academic papers).

### How to tag POS?

POS tagging is a **sequence labeling** task: map a sequence of words $x_1, \dots, x_n$ to a sequence of POS tags $y_1, \dots, y_n$ of the same length.

![POS tagger: Janet will back the bill → NOUN AUX VERB DET NOUN](../../../NLP/fig/nlpB_pos_tagger.png)

- Input: *Janet will back the bill* = $x_1 \dots x_5$.
- Output: $y_1$ = NOUN (*Janet*; UD'de aslında PROPN), $y_2$ = AUX (*will*), $y_3$ = VERB (*back*), $y_4$ = DET (*the*), $y_5$ = NOUN (*bill*).
- Words can take different tags depending on context: *back* could be a noun (*the back of the chair*) but here it is a verb. The tagger uses rules or ML models to read the context.

#### Sources of information for POS tagging

*Janet will back the bill* — *will*: AUX / NOUN / VERB? *back*: NOUN / VERB?

1. **Prior probabilities of word/tag:** *will* is usually an AUX.
2. **Identity of neighboring words:** after *the*, the next word is probably not a verb.
3. **Morphology and word shape:**
    - Prefixes: *unable*: *un-* → ADJ
    - Suffixes: *importantly*: *-ly* → ADV
    - Capitalization: *Janet*: CAP → PROPN

#### Standard algorithms for POS tagging

All are **supervised machine learning** algorithms:

- **Hidden Markov Models (HMMs):** generative, probabilistic; tag transition probabilities + word emission probabilities (Week 8).
- **Conditional Random Fields (CRF) / Maximum Entropy Markov Models (MEMM):** discriminative models that directly learn $P(\text{tags} \mid \text{words})$ from rich features (words, suffixes, context).
- **Neural sequence models** (RNNs or Transformers): learn context representations automatically.
- **Large Language Models (like BERT), fine-tuned.**
- All require a **hand-labeled training set**, and all reach about the same performance (~97% on English).
- All use the information sources above:
    - **Via human-created features:** HMMs and CRFs (ör. suffix, büyük harf).
    - **Via representation learning:** neural LMs (embeddings).

### Challenges with POS Tagging

- **Ambiguity** is the biggest challenge — words can have multiple possible tags.
    - In English, about **15% of word types** are ambiguous (85% unambiguous: *Janet* is always PROPN, *hesitantly* always ADV).
    - But those 15% are very common words, so about **60% of word tokens** are ambiguous.
- Example — ***back***:
    - *earnings growth took a* **back/ADJ** *seat*
    - *a small building in the* **back/NOUN**
    - *a clear majority of senators* **back/VERB** *the bill*
    - *enable the country to buy* **back/PART** *debt*
    - *I was twenty-one* **back/ADV** *then*
- **Context dependency:** nearby words affect the tag — *I will back/VERB you* vs. *a back/NOUN pain*.
- **Unseen words:** words not in the training set (new words, names) are hard to tag.
- **Slang / informal use / idioms** deviate from standard grammar: *lit* = "amazing" (ADJ) vs. *lit* = "illuminated" (VERB, past of *light*).

#### Performance in English

- **97%** of the tags are correct — this has not changed much in the last ~10 years; HMMs, CRFs and BERT perform similarly.
- **The baseline is already ~92%** — the simplest method, the **most frequent class baseline**:
    - Tag every word with its most frequent tag (from the training data).
    - Tag unknown words as nouns (NN).
- Yani %97'lik bir sonuç çok etkileyici görünse de, baseline'ın üzerine sadece ~5 puan ekliyor.

NLTK'da most frequent class baseline = `UnigramTagger` + `DefaultTagger('NN')` backoff; üstüne bigram context eklemek:

```python
>>> from nltk.corpus import brown
>>> brown_tagged_sents = brown.tagged_sents(categories='news')
>>> size = int(len(brown_tagged_sents) * 0.9)
>>> train_sents = brown_tagged_sents[:size]
>>> test_sents = brown_tagged_sents[size:]
>>> t0 = nltk.DefaultTagger('NN')
>>> t1 = nltk.UnigramTagger(train_sents, backoff=t0)
>>> t2 = nltk.BigramTagger(train_sents, backoff=t1)
>>> t2.evaluate(test_sents)
0.844513...
```

> Kaynak: [NLTK Book, Ch. 5 "Categorizing and Tagging Words"](https://www.nltk.org/book/ch05.html) — §5.1–5.2 ve §5.4 "Combining Taggers" (ayrı snippet'ler birleştirildi, uyarlanmıştır). Not: küçük Brown-news verisinde skor %84; %92 baseline büyük Penn Treebank verisi içindir.

Hazır tagger ile (Penn Treebank tagset):

```python
>>> text = word_tokenize("They refuse to permit us to obtain the refuse permit")
>>> nltk.pos_tag(text)
[('They', 'PRP'), ('refuse', 'VBP'), ('to', 'TO'), ('permit', 'VB'), ('us', 'PRP'),
('to', 'TO'), ('obtain', 'VB'), ('the', 'DT'), ('refuse', 'NN'), ('permit', 'NN')]
```

> Kaynak: [NLTK Book, Ch. 5 "Categorizing and Tagging Words"](https://www.nltk.org/book/ch05.html) — §1 "Using a Tagger" (NLTK 3.10.4)

- Aynı kelime (*refuse*, *permit*) bağlama göre hem VBP/VB hem NN alıyor — ambiguity'nin canlı örneği.
- **Brown Corpus** NLTK'da POS etiketli olarak geliyor: `nltk.corpus.brown.tagged_words(tagset='universal')` → `[('The', 'DET'), ('Fulton', 'NOUN'), ...]`.

spaCy ile hem UPOS (`pos_`) hem ayrıntılı Penn tag (`tag_`):

```python
import spacy

nlp = spacy.load("en_core_web_sm")
doc = nlp("Apple is looking at buying U.K. startup for $1 billion")

for token in doc:
    print(token.text, token.lemma_, token.pos_, token.tag_, token.dep_,
            token.shape_, token.is_alpha, token.is_stop)
```

> Kaynak: [Linguistic Features — POS tagging (spaCy)](https://spacy.io/usage/linguistic-features#pos-tagging) — [explosion/spaCy, website/docs/usage/101/_pos-deps.mdx, L14-L23](https://github.com/explosion/spaCy/blob/cb8edd4394654eaa430ad217d5a6beed189e34cd/website/docs/usage/101/_pos-deps.mdx#L14-L23) (spaCy 3.8)

- Dokümandaki çıktıya göre ör. *is* → `AUX` / `VBZ`, *looking* → `VERB` / `VBG`, *U.K.* → `PROPN` / `NNP`.
- Dersin önerisi: [parts-of-speech.info](https://parts-of-speech.info/) online tagger'ında kendi cümleni dene — bir cümlede kaç farklı tag elde edebilirsin?

### Turkish POS Tagging

- **Rich morphology:** derivational morphemes create new words → **larger vocabulary**, **lots of unknown words**, and a **higher rate of word types** than English for a similar-sized corpus.
- **Tagset is not a single label** like NN, ADJ, VERB — it is a **sequence of morphological tags** (Hakkani-Tür et al., 2002).
- Example — *izin*:

| Sentence | Analysis | Meaning |
|---|---|---|
| Yerdeki **izin** temizlenmesi gerek. | iz + Noun + A3sg + Pnon + Gen | *the trace* (izin = izin, genitive) |
| Üzerinde parmak **izin** kalmış. | iz + Noun + A3sg + P2sg + Nom | *your (finger)print* |
| İçeri girmek için **izin** alman gerekiyor. | izin + Noun + A3sg + Pnon + Nom | *permission* |

- Aynı yüzey biçimi üç farklı root/ek kombinasyonundan gelebiliyor; bu yüzden Türkçe POS tagging aslında **morphological disambiguation** problemi.
- Etiket kısaltmaları: A3sg = 3. tekil şahıs uyumu, Pnon = iyelik eki yok, P2sg = 2. tekil iyelik, Gen = genitive (ilgi hâli), Nom = nominative (yalın hâl).

### Named Entity Recognition (NER)

- **Named entities:** word labels for persons, companies, organizations, locations, etc. — entities that have special names.
- **NER** aims to find the named entities in a text and tag their type.
- **Most common tags:**
    - **PER** (Person): *Cahit Arf*
    - **LOC** (Location): *Ankara*
    - **ORG** (Organization): *Sabancı University*
    - **GPE** (Geo-Political Entity): *Ankara* in "*Ankara* decided on the matter" — refers to the government, not just the city.
- LOC vs GPE ayrımı bağlama bağlı.
- **Usually multi-word phrases:** *Sabancı University* → ORG, *Cahit Arf* → PER.
- The definition is often **extended to non-entities**: dates (*25 November 2024* → DATE), prices (*$50* → MONEY), temporal expressions (*next week* → TIME/DATE).

![NER çıktı örneği: United Airlines (ORG), Friday (TIME), $6 (MONEY), Tim Wagner (PER), Chicago (LOC)...](../../../NLP/fig/nlpB_ner_example.png)

#### Why is NER useful?

- **Sentiment analysis:** customers' sentiment toward a specific product or the whole company?
    - *"I love the new iPhone, but Apple's service is disappointing."* → iPhone: positive, Apple: negative.
- **Stance detection:** which candidate does the text support? *"This policy shows that Candidate A is the best choice."* → Candidate A: support.
- **Question answering:** answering questions about an entity — *Who won the Nobel Prize in Physics in 2023?* (NER finds *Nobel Prize in Physics* as an EVENT and the answer as a PER).
- **Information extraction:** extracting facts about entities from text — *Ankara → capital of Türkiye*.

#### Standard algorithms for NER

Supervised machine learning given a human-labeled training set annotated with entity tags:

- **HMMs:** pick the most likely tag sequence from tag transitions + word emissions.
- **CRFs / MEMMs:**
    - **CRF** models the whole tag sequence globally (conditioned on all input features) → better decisions with full sentence context.
    - **MEMM** predicts each tag from the current word, its context and the previous tag (locally normalized).
- **Neural sequence models (RNNs or Transformers):** RNNs capture sequential relations; Transformers use attention to capture long-range dependencies.

![BiLSTM-CRF: kelime embedding'leri ileri (l) ve geri (r) LSTM'den geçiyor, birleşik temsil c_i bir CRF katmanına veriliyor; CRF komşu etiketler arası geçişleri (B-PER → E-PER) birlikte skorluyor.](../../../NLP/fig/nlpB_paper_lample2016_fig1.png)

> Figür: Lample et al. (2016), *Neural Architectures for Named Entity Recognition*, Figure 1 — [arXiv:1603.01360](https://arxiv.org/abs/1603.01360)

- Figür, "neural sequence model + CRF" ikilisinin klasik hâli: alttaki **Bi-LSTM encoder** her kelime için hem sol hem sağ bağlamı özetliyor (feature engineering yok), üstteki **CRF layer** ise etiket dizisini global olarak seçiyor — böylece ör. `I-PER`'in `B-PER`'siz gelmesi gibi geçersiz diziler cezalandırılıyor. Paper IOBES (BIOES) şemasını kullanıyor: *Mark Watney* → `B-PER E-PER`, tek kelimelik *Mars* → `S-LOC`.
- **Large Language Models (like BERT), fine-tuned:** pretrained on massive corpora, capture local and global context, handle ambiguous entities better.

#### Challenges in NER

1. **Segmentation:** in POS tagging each word gets one tag, so there is no segmentation problem. In NER we must **find and segment** entities: what is an entity, what isn't, and where is the boundary?
2. **Type ambiguity:** the same string can have different types depending on context — *Washington*:
    - [PER Washington] was born into slavery... (George Washington gibi bir kişi)
    - [ORG Washington] went up 2 games to 1 (spor takımı)
    - [LOC Washington] had a mild winter (yer)
    - [GPE Washington] passed a primary seatbelt law (eyalet yönetimi)

### BIO Tagging

How can we turn this structured (span) problem into a sequence labeling problem like POS tagging, **with one label per word**?

*[PER Jane Villanueva] of [ORG United], a unit of [ORG United Airlines Holding], said the fare applies to the [LOC Chicago] route.*

- Tags carry **both the boundary and the type** of the entity:
    - **B**: token that **begins** a span
    - **I**: tokens **inside** a span
    - **O**: tokens **outside** of any span
- **Total number of tags: $2N + 1$** — 1 O tag, $N$ B tags, $N$ I tags, where $N$ is the number of entity types (LOC, PER, ...). Ör. 4 tip (PER, LOC, ORG, MISC) → 9 tag.

#### Variations of BIO: IO and BIOES

| Words | IO label | BIO label | BIOES label |
|---|---|---|---|
| Jane | I-PER | B-PER | B-PER |
| Villanueva | I-PER | I-PER | E-PER |
| of | O | O | O |
| United | I-ORG | B-ORG | B-ORG |
| Airlines | I-ORG | I-ORG | I-ORG |
| Holding | I-ORG | I-ORG | E-ORG |
| discussed | O | O | O |
| the | O | O | O |
| Chicago | I-LOC | B-LOC | S-LOC |
| route | O | O | O |
| . | O | O | O |

- **IO:** no B label; all tokens inside an entity are I-TYPE. Simpler ($N + 1$ tags), but **cannot separate two consecutive entities of the same type**.
- **BIO:** B for the first token, I for the rest, O outside — distinguishes the start of a new entity.
- **BIOES:** adds **E** (end: last token of a multi-token entity) and **S** (single-token entity) → more precise boundary information ($4N + 1$ tags). spaCy'nin dokümanında bunun adı **BILUO** (L = last, U = unit).

### Turkish NER

- **First names from common nouns:** *Çiçek, İpek...* — differentiate by surrounding words and capitalization:
    - *İpek çok güzel bir kumaş.* → İpek = O (silk)
    - *İpek bugün ders çalışıyor.* → İpek = B-PER
    - (Cümle başında büyük harf her zaman ipucu değil — bu yüzden bağlam önemli.)
- **Apostrophe (’)** is used to attach suffixes to named entities: *İstanbul’un güzellikleri* → İstanbul = B-LOC.
- **No stemming needed for named entities**, but **stemming the surrounding words helps** NER systems (Şeker & Eryiğit, 2012): *bulunan* → *bulun*.
- **Word order does not help** identify entities, since Turkish is a free word-order language.
- BIO example — *Sabancı Üniversitesi İstanbul’da bulunan bir üniversitedir.*

| Word | BIO tag |
|---|---|
| Sabancı | B-ORG |
| Üniversitesi | I-ORG |
| İstanbul’da | B-LOC |
| bulunan | O |
| bir | O |
| üniversitedir | O |
| . | O |

### NER in code

spaCy (pretrained pipeline, document- ve token-level BIO):

```python
import spacy

nlp = spacy.load("en_core_web_sm")
doc = nlp("San Francisco considers banning sidewalk delivery robots")

# document level
ents = [(e.text, e.start_char, e.end_char, e.label_) for e in doc.ents]
print(ents)

# token level
ent_san = [doc[0].text, doc[0].ent_iob_, doc[0].ent_type_]
ent_francisco = [doc[1].text, doc[1].ent_iob_, doc[1].ent_type_]
print(ent_san)  # ['San', 'B', 'GPE']
print(ent_francisco)  # ['Francisco', 'I', 'GPE']
```

> Kaynak: [Linguistic Features — Named Entity Recognition (spaCy)](https://spacy.io/usage/linguistic-features#named-entities) — [explosion/spaCy, website/docs/usage/linguistic-features.mdx, L553-L568](https://github.com/explosion/spaCy/blob/cb8edd4394654eaa430ad217d5a6beed189e34cd/website/docs/usage/linguistic-features.mdx#L553-L568)

CRF ile NER (feature engineering: kelime, suffix, büyük harf, POS, komşu kelimeler — derste "human-created features" denen şey):

```python
def word2features(sent, i):
    word = sent[i][0]
    postag = sent[i][1]

    features = {
        'bias': 1.0,
        'word.lower()': word.lower(),
        'word[-3:]': word[-3:],
        'word[-2:]': word[-2:],
        'word.isupper()': word.isupper(),
        'word.istitle()': word.istitle(),
        'word.isdigit()': word.isdigit(),
        'postag': postag,
        'postag[:2]': postag[:2],
    }
    if i > 0:
        word1 = sent[i-1][0]
        postag1 = sent[i-1][1]
        features.update({
            '-1:word.lower()': word1.lower(),
            '-1:word.istitle()': word1.istitle(),
            '-1:word.isupper()': word1.isupper(),
            '-1:postag': postag1,
            '-1:postag[:2]': postag1[:2],
        })
    else:
        features['BOS'] = True

    if i < len(sent)-1:
        word1 = sent[i+1][0]
        postag1 = sent[i+1][1]
        features.update({
            '+1:word.lower()': word1.lower(),
            '+1:word.istitle()': word1.istitle(),
            '+1:word.isupper()': word1.isupper(),
            '+1:postag': postag1,
            '+1:postag[:2]': postag1[:2],
        })
    else:
        features['EOS'] = True

    return features
```

```python
crf = sklearn_crfsuite.CRF(
    algorithm='lbfgs',
    c1=0.1,
    c2=0.1,
    max_iterations=100,
    all_possible_transitions=True
)
crf.fit(X_train, y_train)
```

> Kaynak: [Tutorial — sklearn-crfsuite documentation](https://sklearn-crfsuite.readthedocs.io/en/latest/tutorial.html) — "Features" ve "Training" bölümleri (CoNLL 2002 İspanyolca NER, `nltk.corpus.conll2002`). Tutorial'ın import satırlarında eski `sklearn.cross_validation` / `sklearn.grid_search` modülleri var; güncel scikit-learn'de bunlar `sklearn.model_selection` altında.

- Değerlendirme: `O` tag'i çok baskın olduğu için tutorial F1'i `O` hariç etiketler üzerinden hesaplıyor (`metrics.flat_f1_score(..., labels=labels)`); sonuç ≈ 0.77.

Hugging Face ile fine-tuned bir BERT türevi (token classification):

```py
>>> from transformers import pipeline

>>> classifier = pipeline("ner", model="stevhliu/my_awesome_wnut_model")
>>> classifier(text)
[{'entity': 'B-location',
  'score': 0.42658573,
  'index': 2,
  'word': 'golden',
  'start': 4,
  'end': 10},
 ...
```

> Kaynak: [Token classification — Hugging Face Transformers docs](https://huggingface.co/docs/transformers/tasks/token_classification) — [huggingface/transformers, docs/source/en/tasks/token_classification.md, L319-L351](https://github.com/huggingface/transformers/blob/1d95f4f02a6d2dbfbbe5373b8af2325449259d3a/docs/source/en/tasks/token_classification.md#L319-L351) (çıktı kısaltıldı; `text = "The Golden State Warriors are an American professional basketball team based in San Francisco."`)

- Önemli detay (aynı guide): subword tokenization bir kelimeyi birden çok token'a böler; BIO label'larını hizalamak için sadece kelimenin **ilk subword**'üne label verilir, diğerlerine ve `[CLS]`/`[SEP]`'e `-100` atanır (loss'ta yok sayılır).

### Summary (Week 7)

- Morphology analyzes the structure of words and helps POS tagging and NER.
- Morphological analysis, POS and NER all help NLP tasks such as sentiment analysis, speech recognition and machine translation.
- English POS and NER performance has been similar for the last ~10 years.
- Morphologically rich languages such as Turkish are harder to analyze, but POS/NER performance is still satisfactory — these are easier to model than semantic properties.

### Sık yapılan hatalar / sınav tuzakları

- **Type vs token:** İngilizcede kelime *type*'larının ~%15'i ambiguous ama *token*'ların ~%60'ı — çünkü ambiguous kelimeler çok sık geçen kelimeler.
- **Most frequent class baseline** ~%92: her kelimeye eğitimdeki en sık tag'i ver, bilinmeyenlere NN.
- BIO'da tag sayısı **$2N+1$**; IO'da $N+1$; BIOES'te $4N+1$.
- IO etiketlemede ardışık aynı tipteki iki entity ayrılamaz; BIO'da ikincisi yeni bir **B-** ile başlar.
- **Segmentation** NER'e özgü bir zorluk; POS tagging'de her kelime tek tag aldığı için yoktur.
- LOC vs GPE: aynı kelime (*Ankara*) bağlama göre değişir; "karar verdi" gibi bir eylem varsa GPE.
- Türkçe POS tag'i tek bir etiket değil, **morfolojik feature dizisi**dir.

### Endüstride

- **spaCy** (`en_core_web_*`, `tr` için topluluk modelleri), **Stanza**, **Flair** üretim seviyesinde POS + NER sağlar; spaCy NER BILUO şemasıyla çalışır.
- Modern NER çoğunlukla **fine-tuned Transformer** (BERT/RoBERTa/XLM-R) + `AutoModelForTokenClassification`; Türkçe için ör. BERTurk tabanlı modeller.
- **CRF** (sklearn-crfsuite) az veri, hızlı inference ve açıklanabilir feature gerektiğinde hâlâ güçlü bir baseline; BiLSTM-CRF de klasik bir mimari.
- Endüstride NER çıktıları genellikle **entity linking** (Wikidata ID'lerine bağlama), PII maskeleme (KVKK/GDPR) ve arama facet'leri için kullanılır.
- Değerlendirme span-level F1 ile yapılır (ör. `seqeval` kütüphanesi, CoNLL-2003 standardı).

### Pratik

Dersin Tophat egzersizlerinden:

- **Soru:** Write a word that can have multiple part-of-speech tags with the tags.
    - **Cevap (slayttan):** *bear* — noun (*a bear*), verb (*bear the weight*), adj (*the great bear market*). Diğer: *back* (ADJ/NOUN/VERB/PART/ADV).
- **Soru:** Tag the following sentence with BIO tagging: *EU decided to impose fines on Apple products, reported by Washington Post.*
    - **Cevap:**

| Kelime | Etiket |
|---|---|
| EU | B-GPE (ya da B-ORG) |
| decided, to, impose, fines, on | O |
| Apple | B-ORG |
| products , reported by | O |
| Washington | B-ORG |
| Post | I-ORG |
| . | O |

- **Soru:** 5 entity tipi olan bir şemada BIO kaç tag kullanır?
    - **Cevap:** $2 \cdot 5 + 1 = 11$.
- **Soru:** *Sabancı Üniversitesi İstanbul’da bulunan bir üniversitedir.* cümlesini BIOES ile etiketle.
    - **Cevap:** Sabancı = B-ORG, Üniversitesi = E-ORG, İstanbul’da = S-LOC, diğerleri O.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 18 "Sequence Labeling for Parts of Speech and Named Entities". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/)
- Nivre, J. et al. (2016). Universal Dependencies v1: A Multilingual Treebank Collection. LREC. [ACL Anthology L16-1262](https://aclanthology.org/L16-1262/); tagset: [universaldependencies.org/u/pos](https://universaldependencies.org/u/pos/)
- Hakkani-Tür, D. Z., Oflazer, K., & Tür, G. (2002). Statistical morphological disambiguation for agglutinative languages. *Computers and the Humanities*, 36, 381–410. [doi:10.1023/A:1020271707826](https://doi.org/10.1023/A:1020271707826)
- Şeker, G. A. & Eryiğit, G. (2012). Initial Explorations on using CRFs for Turkish Named Entity Recognition. COLING 2012. [ACL Anthology C12-1150](https://aclanthology.org/C12-1150/)
- Tjong Kim Sang, E. F. & De Meulder, F. (2003). Introduction to the CoNLL-2003 Shared Task: Language-Independent Named Entity Recognition. [ACL Anthology W03-0419](https://aclanthology.org/W03-0419/)
- Lafferty, J., McCallum, A., & Pereira, F. (2001). Conditional Random Fields: Probabilistic Models for Segmenting and Labeling Sequence Data. ICML.
- Lample, G., Ballesteros, M., Subramanian, S., Kawakami, K., & Dyer, C. (2016). Neural Architectures for Named Entity Recognition. NAACL. [arXiv:1603.01360](https://arxiv.org/abs/1603.01360)
- Bird, S., Klein, E., & Loper, E. *Natural Language Processing with Python* (NLTK Book), [Chapter 5](https://www.nltk.org/book/ch05.html).
- [spaCy Linguistic Features](https://spacy.io/usage/linguistic-features); [sklearn-crfsuite tutorial](https://sklearn-crfsuite.readthedocs.io/en/latest/tutorial.html); [HF Token classification guide](https://huggingface.co/docs/transformers/tasks/token_classification)
