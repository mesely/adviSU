---
course: NLP
course_title: "Natural Language Processing"
title: "Week 7 — Morphology"
language: tr
source: NLP/21_week7_morphology.md
covers:
  - "Morphology nedir: morpheme, stem, affix (prefix / suffix / infix); inflectional vs derivational, compound, clitic."
  - "Diller arası inflection farkları (English, Spanish, Luganda, Japanese) ve Türkçenin agglutinative yapısı."
  - "Morphological parsing: surface form → lexical form; zorluklar (irregular forms, spelling rules, blocking)."
  - "Neden morfolojik analiz gerekir; neden \"tüm türevleri sözlüğe yaz\" çalışmaz (Türkçe, Almanca)."
  - "Finite-state machines / transducers (FSA, FST), parsing ve generation aşamaları, ambiguity; Türkçe için Sak et al. (2011)."
sections:
  - {line: 41, title: "From meaning to structure"}
  - {line: 46, title: "What is Morphology?"}
  - {line: 61, title: "Stems and Affixes"}
  - {line: 78, title: "Affix Effects"}
  - {line: 93, title: "Inflections in Languages"}
  - {line: 102, title: "Morphological Parsing"}
  - {line: 133, title: "Why do we need morphological analysis?"}
  - {line: 151, title: "Parsing and Generation"}
  - {line: 159, title: "Morphological Modeling with Finite-State Machines"}
  - {line: 207, title: "Turkish Computational Morphology"}
  - {line: 229, title: "Morphology in code"}
  - {line: 283, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 292, title: "Endüstride"}
  - {line: 299, title: "Pratik"}
  - {line: 310, title: "Kaynaklar"}
---

## Week 7 — Morphology

**Bu bölümde:**

- Morphology nedir: morpheme, stem, affix (prefix / suffix / infix); inflectional vs derivational, compound, clitic.
- Diller arası inflection farkları (English, Spanish, Luganda, Japanese) ve Türkçenin agglutinative yapısı.
- Morphological parsing: surface form → lexical form; zorluklar (irregular forms, spelling rules, blocking).
- Neden morfolojik analiz gerekir; neden "tüm türevleri sözlüğe yaz" çalışmaz (Türkçe, Almanca).
- Finite-state machines / transducers (FSA, FST), parsing ve generation aşamaları, ambiguity; Türkçe için Sak et al. (2011).

### From meaning to structure

- **Last week:** semantics — the *meaning* of words.
- **This week:** **morphology** — the *internal structure* of words.

### What is Morphology?

- **Morphology** is the study of how words are formed from smaller units called morphemes.
- A **morpheme** is the smallest unit of meaning or grammatical function in a language.
- Example in English — *cats*:
    - **cat** (base/root word): meaning "a feline".
    - **-s** (suffix): indicates plural.

#### English vs. other languages

- English has a relatively simple morphology.
- Languages like **Turkish, Hungarian, Japanese and Korean** are much richer in morphology.
- **Turkish is agglutinative** (eklemeli): morphemes are concatenated one after another in a chain to create complex words.
    - *muvaffakiyetsizleştiricileştiriveremeyebileceklerimizdenmişsinizcesine* — tek bir Türkçe kelime; onlarca morpheme art arda eklenmiş.

### Stems and Affixes

- Odak İngilizce morfolojisi, ama yapı ve zenginlik farkını göstermek için Türkçe örnekler de var.
- Words are built from:
    - **Stems:** the base / root of the word — usually dictionary words that carry the main meaning: *book* (noun), *run* (verb), *byte* (noun), *see* (verb), *harm* (noun/verb).
    - **Affixes:** smaller units added to stems to create new words or modify their meaning / grammatical function.

#### Three types of affixes

| Type | Where | Example |
|---|---|---|
| **Prefix** | beginning of the stem | *mega-byte*: prefix *mega-* (large) + stem *byte* |
| **Suffix** | end of the stem | *harm-less*: stem *harm* + suffix *-less* (without) |
| **Infix** | inside the stem | English'te çok nadir, sadece informal: *un-frickin-believable*; Tagalog ve Arapça gibi dillerde yaygın (Tagalog: *sulat* "write" → *s-um-ulat*) |

- Not: *mothers-in-law* bir infix örneği değildir; çoğul eki bir compound'un ortasındaki head'e (*mother*) gelmiş, ama ek yine *mother* kelimesine suffix olarak eklenir.

### Affix Effects

Affixes differ in whether they change the grammatical category of a word.

- **Inflectional affixes:** do **not** change the grammatical category; they modify the grammatical form (tense, number, person, comparison).
    - *read → reading*: still a verb.
    - Examples: **-s** (*cat → cats*), **-ing** (*walk → walking*), **-ed** (*walk → walked*), comparative **-er** (*fast → faster*).
- **Derivational affixes:** change the grammatical category and/or the meaning of a word.
    - *nation → national*: noun → adjective.
    - Examples: **-ful** (*hope → hopeful*), **-able** (*read → readable*), **-al** (*nation → national*), **un-** (*happy → unhappy*), agentive **-er** (*teach → teacher*: verb → noun).
- **Compound words:** created by combining two stems — *football* = *foot* + *ball*.
- **Clitics:** affix-like forms that attach to other words but remain somewhat separate syntactically: *I'm* (I am), *we're* (we are).

Bunu şöyle düşün: inflection kelimenin "kılığını" değiştirir (zaman, sayı), derivation ise kelimeyi başka bir kelimeye dönüştürür (yeni bir sözlük girdisi).

### Inflections in Languages

| Language | Inflection focus | Explanation | Examples |
|---|---|---|---|
| English | Plurality (nouns), person (verbs) | Inflection marks plurality for nouns and agreement with the subject's person/number for verbs | *bird → birds*; *you eat → she eats* |
| Spanish | Gender-based inflection | Nouns, adjectives and articles change form by gender (masculine / feminine) | *niño → niña* (boy → girl), *el niño → la niña* |
| Luganda | Many noun classes ("ten genders") | Nouns are grouped into about ten noun classes (genders), each with its own prefixes / agreement | different class prefixes per gender |
| Japanese | Tense, negation, politeness (verbs) | Verbs inflect for past/present, positive/negative and casual/polite | 死ぬ *shinu* "die", 死なない *shinanai* "does not die", 死ななかった *shinanakatta* "did not die", 死にませんでした *shinimasendeshita* "did not die (polite)" |

### Morphological Parsing

- **Morphological parsing** = transforming a word's **surface form** (how it appears in text) into its **lexical form** (its underlying morphemes and grammatical features).
- Goal: break words down into their components — morphemes.
- **Surface form:** how the word appears in everyday usage: *cats, walking, smoothest*.
- **Lexical form:** the underlying representation — root/stem + part of speech + grammatical features (plural, tense, degree):

| Surface form | Lexical form | Açıklama |
|---|---|---|
| cats | cat+N+PL | root *cat*, noun, plural |
| walking | walk+V+PresPart | root *walk*, verb, present participle |
| smoothest | smooth+Adj+Sup | root *smooth*, adjective, superlative |

- **Process:** take a surface word → identify and separate its root (stem), affixes (prefixes, suffixes, inflectional markers) and grammatical features (tense, number, degree).

#### Challenges in morphological parsing

1. **Irregular forms** — rules don't apply consistently:
    - Plural nouns: regular *cat → cats, dog → dogs*; irregular *knife → knives* (spelling + pronunciation change).
    - Verbs: regular *walk → walked, play → played*; irregular *run → ran, go → went*.
    - Irregular forms need special handling (exception lists) since they don't follow predictable patterns.
2. **Rules for adding affixes (spelling rules)** — even regular forms have rules:
    - Add *e* before suffix *-s*: words ending in *-sh, -ch, -x, -s, -z* take *-es*: *sash → sashes*, *fox → foxes*.
    - Such rules must be explicitly encoded for accurate parsing.
3. **Blocking** — "semi-application" of morphological rules: a productive rule applies to some words but not to others, often because an existing word already fills that slot.
    - *Noun + -ful → Adjective*: *success → successful* works, but *intelligence → \*intelligenceful* is blocked because *intelligent* already exists.
    - *child → \*childs* is blocked by the irregular *children*.
    - Other reasons: phonological constraints — some sound combinations are unnatural or hard to pronounce.
    - *beauty → beautify* works, but *happy → \*happify* sounds unnatural (*make happy* is used instead) — bu örnek ders notundan; klasik blocking'den çok "üretkenliği sınırlı ek" örneği.
    - Slayttaki soru: "Any other blocking examples you can think of?" — ör. *steal → \*stealer* (blocked by *thief*).

### Why do we need morphological analysis?

1. **Combining words with the same roots:** *run, running, runs, ran* all share the root *run*; grouping them keeps text analysis, classification and summarization consistent.
2. **Grammatical parsing requires morphological parsing:** to find subject / verb / object, the parser first needs each word's root and grammatical role (grammatical parsing'i ilerleyen haftalarda göreceğiz).
3. **Search engines:** searching for *bears* should also bring documents with *bear*, *bearing*... Without morphology the engine only matches the exact string.
4. **Spell checking:** *runned* → root *run* + wrong past-tense suffix → suggest *ran*; similarly *goed → went*, *swimmed → swam*.
5. **POS tagging:** morphological parsing helps POS tagging by identifying roots, affixes and features (tense, plurality, gender).

#### Why not generate all derived words and store them in a dictionary?

- Works more or less for English (few inflections), but is **infeasible for morphologically rich, productive languages**.
- **Turkish:** a verb can take ~10 suffixes; some verbs have around **40K possible forms**.
    - *gelmek* (to come): *gel-ecek* (will come), *gel-e-me-di* (could not come), *gel-e-bil-ecek-miyiz?* (will we be able to come?).
- **German noun compounding** has no theoretical limit:
    - *Schneeball* (snowball) → *Schneeballschlacht* (snowball fight) → *Schneeballschlachtmeisterschaft* (snowball fight championship).
- **Morphological parsing** instead breaks words into roots and affixes on the fly, saving space:
    - *Schneeballschlachtmeisterschaft* → *Schnee* (snow) + *Ball* (ball) + *Schlacht* (fight) + *Meisterschaft* (championship).

### Parsing and Generation

- **Parsing:** surface word → lexical form. *cats* → *cat + N + PL* (cat = root, N = noun, PL = plural).
    - Parsing is broader: it analyzes structure *and* grammar of the word.
- **Generation:** lexical form → surface form. *cat + N + PL* → *cats*.
- **Representation by morphemes:** *cat + s* (smallest meaningful units only).
    - Morpheme representation only splits the word into meaningful pieces; parsing goes further and adds grammatical analysis (N, PL).

### Morphological Modeling with Finite-State Machines

- **Morphemes are concatenated regularly** — predictable patterns (*cat* + *-s* → *cats*).
- **No long-range dependencies** — morphology only involves nearby morphemes, not distant parts of a sentence (*un-* in *unhappiness* attaches locally).
- Therefore **finite-state machines (FSM)** are a natural model for morphology.
- **What is an FSM?** An abstract machine with a finite number of states and transition rules between the states. At any moment it is in exactly one state and moves according to the rules.

![FSM örneği: WORK, HOME, BED durumları ve take train / sleep / wake geçişleri](../../../NLP/fig/nlpB_fsm_work_home.png)

- **States** (daireler): WORK, HOME, BED.
- **Transitions** (oklar), her birinin bir tetikleyicisi var: *take train* (WORK ↔ HOME), *sleep* (HOME → BED), *wake* (BED → HOME).
- Morfolojide: FSM bir "root" durumunda başlar (*cat*); *-s* geçişiyle "plural" durumuna gider (*cats*).

#### Morphology FSMs, NFAs and FSTs

- You can model morphology with an FSM whose arcs are letters or morphemes.
- **Multiple outgoing arcs** with the same label are allowed → **nondeterministic finite-state automaton (NFA)**.
- A plain automaton only *recognizes* (accepts / rejects) a string. If each arc carries an input:output pair, the automaton maps between two representations → **finite-state transducer (FST)**.
    - Run in one direction it does **parsing** (surface → lexical); in the other direction it does **generation** (lexical → surface).
    - Example: input *cat +N +PL* ↔ output *cats*.

![Harf harf ilerleyen bir FSA: mop, moth, pop, star, stop, top kelimelerini tanıyor; siyah daire final state](../../../NLP/fig/nlpB_fsa_words.png)

- Yukarıdaki FSA, McCandless'in blog yazısındaki örnek: aynı önekleri / sonekleri paylaşan kelimeler ortak durumları kullanıyor; final (siyah) duruma ulaşan her yol geçerli bir kelime.

![J&M Fig. 3.13: regular / irregular İngilizce isim çekimi için FSA; ^ morpheme boundary, # word boundary](../../../NLP/fig/nlpB_fsa_noun_inflection.png)

- **Noun inflection FSA (J&M):**
    - $q_0$'dan üç yol: *reg-noun* (cat), *irreg-sg-noun* (goose), *irreg-pl-noun* (geese).
    - *reg-noun* → $+N$ → $+Sg$ (`#`) veya $+Pl$ (`^s#`): yani plural için morpheme boundary `^` sonra *s* sonra word boundary `#`.
    - Irregular yollarda *-s* eklenmez: *goose +N +Sg #*, *geese +N +Pl #*.

#### Stages of parsing and generation (two-level view)

- **Stage 1 — Lexical form → morphemes (intermediate form):**
    - *cat +N +PL* → *cat^s#* (`^` = morpheme boundary, `#` = end of word). Karakter karakter: c-a-t-N-PL-#.
- **Stage 2 — Morphemes → surface form** via rule-based conversion (spelling rules):
    - *cat^s#* → *cats* (regular plural).
    - *hex^s#* → *hexes* (e-insertion: *-x* + *-s* → *-xes*).
    - *sob^ing#* → *sobbing* (consonant doubling).

#### Ambiguity

- **Generation is deterministic:** there is one way to go from lexical to surface form — *cat +N +PL* always gives *cats*.
- **Parsing is usually non-deterministic:** a surface form can have several analyses.
    - Final *-s*: does it come from **N + PL** (*cats*) or **V + 3rd person singular** (*runs*)? *walks* için ikisi de mümkün.
- **These ambiguities are not resolved by FSTs**: an FST can list all analyses but has no mechanism to use the sentence context to pick one → we need context / probabilistic models (POS tagging, Viterbi).

### Turkish Computational Morphology

- Many morphemes stitched together in one word.
- Same-sounding morphemes can have different meanings → ambiguity (*kediler-i*: "onun kedileri" mi "kedileri (accusative)" mi?).
- Very regular — few irregular forms compared to English.
- But creating an FST needs increased effort (vowel harmony, consonant alternations, long morphotactics).

#### Example literature — Sak et al. (2011)

Sak, Güngör ve Saraçlar'ın Türkçe morfolojik parser'ı şu bileşenlerden oluşuyor:

- **A stem lexicon with POS tags:** root words with their tags, e.g. *kedi* [Noun].
- **A model for morpheme ordering (morphotactics):** which suffix may follow which.
    - Example: *kedi + lAr [A3pl] + SH [P3sg] + [Nom]* → *kedileri* "his/her cats".
    - Büyük harfler (A, H) **arşifonem**: ünlü uyumuna göre yüzeyde değişen sesler (*lAr* → *-ler / -lar*).
- **A phonological alternation component:** rules for Turkish vowel harmony and consonant changes.
    - Example: *YH* [Acc] — the accusative (belirtme hâli) suffix adapts to the previous vowel and gets a buffer *y* after a vowel: *kedi → kediyi*, *ev → evi*, *okul → okulu*.
- **Viterbi decoding for disambiguation:** the parser produces all candidate analyses; a statistical model with Viterbi decoding picks the most probable sequence of analyses in the sentence context.
    - Example: *kediler-i* may be "the cats (acc.)" or "his/her cats"; the context decides.

- **OpenFST:** kendi FST'lerini kurmak için C++ kütüphanesi — [openfst.org](https://www.openfst.org/twiki/bin/view/FST/WebHome) ve [örnekler](https://www.openfst.org/twiki/bin/view/FST/FstExamples).

### Morphology in code

Stemming (kural tabanlı ek kırpma) ile morfolojik analiz farklı şeylerdir: stemmer sadece sonekleri keser (çıktı sözlük kelimesi olmayabilir), morphological analyzer lemma + feature üretir.

```python
>>> from nltk.stem.porter import *
>>> stemmer = PorterStemmer()
>>> plurals = ['caresses', 'flies', 'dies', 'mules', 'denied',
...            'died', 'agreed', 'owned', 'humbled', 'sized',
...            'meeting', 'stating', 'siezing', 'itemization',
...            'sensational', 'traditional', 'reference', 'colonizer',
...            'plotted']
>>> singles = [stemmer.stem(plural) for plural in plurals]
>>> print(' '.join(singles))
caress fli die mule deni die agre own humbl size meet
state siez item sensat tradit refer colon plot
```

> Kaynak: [Stemmers — NLTK HOWTO](https://www.nltk.org/howto/stem.html) — NLTK 3.10.4, "Unit tests for the Porter stemmer"

- Dikkat: *flies → fli*, *colonizer → colon* — stemmer morfolojiyi bilmez, sadece kural uygular.

spaCy ile lemma + morphological features (lexical form'un modern karşılığı):

```python
import spacy

nlp = spacy.load("en_core_web_sm")
print("Pipeline:", nlp.pipe_names)
doc = nlp("I was reading the paper.")
token = doc[0]  # 'I'
print(token.morph)  # 'Case=Nom|Number=Sing|Person=1|PronType=Prs'
print(token.morph.get("PronType"))  # ['Prs']
```

> Kaynak: [Linguistic Features — Morphology (spaCy)](https://spacy.io/usage/linguistic-features#morphology) — [explosion/spaCy, website/docs/usage/linguistic-features.mdx, L65-L74](https://github.com/explosion/spaCy/blob/cb8edd4394654eaa430ad217d5a6beed189e34cd/website/docs/usage/linguistic-features.mdx#L65-L74)

```python
import spacy

# English pipelines include a rule-based lemmatizer
nlp = spacy.load("en_core_web_sm")
lemmatizer = nlp.get_pipe("lemmatizer")
print(lemmatizer.mode)  # 'rule'

doc = nlp("I was reading the paper.")
print([token.lemma_ for token in doc])
# ['I', 'be', 'read', 'the', 'paper', '.']
```

> Kaynak: [Linguistic Features — Lemmatization (spaCy)](https://spacy.io/usage/linguistic-features#lemmatization) — [explosion/spaCy, website/docs/usage/linguistic-features.mdx, L126-L137](https://github.com/explosion/spaCy/blob/cb8edd4394654eaa430ad217d5a6beed189e34cd/website/docs/usage/linguistic-features.mdx#L126-L137)

- spaCy dokümanındaki tabloya göre aynı yüzey biçimi *read* farklı bağlamda farklı feature alır: *I read the paper yesterday* → `Tense=Past`; *I read the paper* (her gün) → `Tense=Pres`. Bu, FST'nin çözemediği ambiguity'nin istatistiksel model ile bağlamdan çözülmesi.

### Sık yapılan hatalar / sınav tuzakları

- **Inflectional vs derivational:** kategori değişiyorsa derivational. *-er* iki türlüdür: comparative *-er* (*faster*) inflectional, agentive *-er* (*teacher*) derivational.
- **Surface vs lexical form** karıştırılmamalı: *cats* surface, *cat+N+PL* lexical. Parsing: surface → lexical; generation: lexical → surface.
- **Generation deterministic, parsing non-deterministic.** FST belirsizliği çözmez; sadece olası analizleri üretir.
- Morphology için FSM yeterlidir çünkü **long-range dependency yoktur**; sentence syntax için (iç içe yapılar) FSM yetmez → CFG (Week 9).
- **Blocking**: kural uygulanabilir göründüğü halde mevcut bir kelime yüzünden uygulanmaz (*intelligenceful* ← *intelligent*).
- Stemming ≠ lemmatization: stem sözlük kelimesi olmayabilir (*fli*), lemma sözlük biçimidir (*fly*).

### Endüstride

- **Arama motorları** (Elasticsearch/OpenSearch, Lucene) analyzer zincirinde stemmer/lemmatizer kullanır; Türkçe için ayrı analyzer'lar (ör. Lucene `TurkishAnalyzer`, Zemberek tabanlı eklentiler) vardır. Lucene'in sözlük yapıları FST ile tutulur (McCandless'in blog yazısı tam bunu anlatıyor).
- **spaCy** `Morphologizer` ve `Lemmatizer`, **Stanza**, **UDPipe** Universal Dependencies feature'larını (`Case`, `Number`, `Tense`...) üretir.
- **Türkçe için**: Zemberek-NLP, TRmorph (FST tabanlı, Foma/HFST ile) yaygın morfolojik analizörler.
- Modern LLM'ler morfolojiyi açıkça modellemez; subword tokenization (BPE/WordPiece) ekleri kısmen ayrı token olarak yakalar. Ama Türkçe gibi dillerde aynı içerik İngilizceye göre çok daha fazla token'a bölünebilir.

### Pratik

- **Soru:** Aşağıdakileri inflectional / derivational olarak sınıflandır: *walked, unhappy, books, national, hopeful, taller.*
    - **Cevap:** inflectional: *walked, books, taller*; derivational: *unhappy, national, hopeful*.
- **Soru:** *smoothest*, *walking*, *knives* için lexical form yaz.
    - **Cevap:** *smooth+Adj+Sup*, *walk+V+PresPart*, *knife+N+PL*.
- **Soru:** *foxes* kelimesinin iki aşamalı (lexical → intermediate → surface) üretimini göster.
    - **Cevap:** *fox +N +PL* → *fox^s#* → (e-insertion) *foxes*.
- **Soru (slayt):** Başka bir blocking örneği düşün.
    - **Cevap (örnek):** *\*stealer* (← *thief*), *\*childs* (← *children*), *\*goed* (← *went*).

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 2 "Words and Tokens"; 2nd ed. Chapter 3 "Words and Transducers" (Fig. 3.13 bu bölümden). [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/)
- Sak, H., Güngör, T., & Saraçlar, M. (2011). Resources for Turkish morphological processing. *Language Resources and Evaluation*, 45, 249–261. [doi:10.1007/s10579-010-9128-6](https://doi.org/10.1007/s10579-010-9128-6)
- McCandless, M. (2013). Build your own finite state transducer. [blog.mikemccandless.com](https://blog.mikemccandless.com/2013/06/build-your-own-finite-state-transducer.html)
- OpenFST Library. [openfst.org](https://www.openfst.org/twiki/bin/view/FST/WebHome)
- NLTK 3.10.4 — [Stemmers HOWTO](https://www.nltk.org/howto/stem.html)
- spaCy 3.8 — [Linguistic Features](https://spacy.io/usage/linguistic-features)
