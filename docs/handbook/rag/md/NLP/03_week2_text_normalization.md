---
course: NLP
course_title: "Natural Language Processing"
title: "Week 2 — Text Normalization, Tokenization and BPE"
language: tr
source: NLP/03_week2_text_normalization.md
covers:
  - "Text normalization nedir, hangi adımlardan oluşur (case-folding, tokenization, lemmatization, stemming, sentence segmentation)."
  - "Tokenization kararları: boşluk, noktalama, hyphen, clitic, named entity; farklı diller (Çince, Japonca)."
  - "Top-down (rule-based) vs bottom-up (data-driven) tokenization."
  - "Byte-Pair Encoding (BPE): token learner ve token segmenter, adım adım örnek."
  - "Lemmatization vs stemming (Porter Stemmer), Türkçe morfolojinin zorluğu."
  - "Sentence segmentation ve \"her nokta cümle sonu değildir\" problemi."
sections:
  - {line: 39, title: "Text Normalization"}
  - {line: 55, title: "Tokenization"}
  - {line: 131, title: "Bottom-up tokenizers"}
  - {line: 353, title: "Lemmatization"}
  - {line: 395, title: "Stemming"}
  - {line: 436, title: "Lemmatization vs Stemming"}
  - {line: 446, title: "Sentence Segmentation"}
  - {line: 485, title: "Text normalization — genel ders"}
  - {line: 491, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 501, title: "Endüstride"}
  - {line: 508, title: "Kaynaklar"}
---

## Week 2 — Text Normalization, Tokenization and BPE

**Bu bölümde:**

- Text normalization nedir, hangi adımlardan oluşur (case-folding, tokenization, lemmatization, stemming, sentence segmentation).
- Tokenization kararları: boşluk, noktalama, hyphen, clitic, named entity; farklı diller (Çince, Japonca).
- Top-down (rule-based) vs bottom-up (data-driven) tokenization.
- Byte-Pair Encoding (BPE): token learner ve token segmenter, adım adım örnek.
- Lemmatization vs stemming (Porter Stemmer), Türkçe morfolojinin zorluğu.
- Sentence segmentation ve "her nokta cümle sonu değildir" problemi.

### Text Normalization

- **Essential step in NLP tasks:** Text normalization is a critical first step in most NLP tasks. Without normalization, variations in text (such as capitalization, pluralization, etc.) could lead to inconsistency in the data processing.
- **Transforming text into a uniform format:** The goal is to standardize the text, making sure different forms of the same entity are treated identically. For example:
    - `U.S.A.` and `USA` should be considered the same entity, so normalization unifies them to a single representation, e.g. "USA".
    - Words like *cat*, *cats* and *cat's* should all be reduced to their root form, *cat*, so they are processed as the same concept.

#### Steps in text normalization

- **Case-folding:** Converting all characters to lower case (or sometimes upper case). "Hello" → "hello". Böylece sistem kelimeleri sadece büyük/küçük harf yüzünden farklı saymaz.
- **Tokenization:** Breaking down text into smaller components, typically words or phrases. "I am learning NLP" → `["I", "am", "learning", "NLP"]`.
- **Lemmatization:** Reduces words to their base or dictionary form, the **lemma**. Unlike stemming, lemmatization takes into account the morphological analysis of words. "running" → "run".
- **Stemming:** A simpler form of normalization where words are reduced to a root form by stripping suffixes. "happiness" → "happi". Stemming can produce non-dictionary words.
- **Sentence segmentation:** Splitting a text into sentences — useful for tasks where sentence boundaries matter.
- Adımlar bağlama göre değişir. Örneğin sosyal medya verisinde emojilerin silinmesi (ya da tam tersine korunması) gerekebilir.

### Tokenization

- **Dividing text into smaller meaningful units — tokens:**
    - Tokenization is the process of splitting a text into tokens, which could be words, phrases, or other meaningful parts.
    - "The cat is on the roof" → `["The", "cat", "is", "on", "the", "roof"]`.
- **How to separate tokens?**
    - **Spaces:** The most common way of separating words (yukarıdaki örnekte olduğu gibi).
    - **Punctuations:** Punctuation also defines token boundaries. "Hello, world!" içinde virgül ve ünlem işareti ayırıcıdır (ve çoğu zaman kendileri de ayrı token olur).
- **Should hyphens stay?**
    - **up-to-date:** Depending on the approach, hyphenated compounds might stay as a single token or be broken into separate words.
    - **well-being:** One token or two?
    - **check-in:** One unit or two distinct words? This depends on your specific task.

#### Top-down vs bottom-up tokenization

Soru: token'lara bölerken kural mı yazalım, yoksa veriden istatistiksel pattern mi öğrenelim?

| | Rule-based (top-down) | Statistical / data-driven (bottom-up) |
|---|---|---|
| Nasıl? | Önceden tanımlı kurallar: boşluk, noktalama, regex | Token sınırlarını veriden öğrenir |
| Örnek | Boşluk ve noktalamaya göre bölen bir regex | Model "New York"un tek birim olduğunu öğrenir; BPE alt-kelimeleri öğrenir |
| Avantaj | Predictable, regex ile kolay yazılır | Kural çıkarmaya gerek yok, flexible, farklı veri setlerine uyum sağlar |
| Dezavantaj | Bazı bağlam/dillerdeki nüansları kaçırabilir | Training data gerekir; output farklı dataset ile değişebilir |

#### Top-down tokenization considerations

When creating rules for tokenization in English, consider:

- **Punctuations are important:**
    - **Separate:** sentence-marking periods, commas (parser'lar için ayrı token olmalı).
    - **Keep in:** dots in numbers (`5.99$`) and abbreviations (`Ph.D.`). "He earned a Ph.D. at 5.99 dollars" cümlesinde "Ph.D." veya "5.99" bölünmemeli.
- **Clitics:** `'m`, `'re`, `'ll` → expand or keep as they are? "I'm" → "I am", "they're" → "they are", "She'll" → "She will".
- **Hyphenated compound words:** keep them as one token ("up-to-date").
- **Named entities:** do not break names of places or organizations — "New York", "Sabancı University".

These rules ensure that tokens are meaningful, and important words or phrases stay together during text processing.

NLTK Book'taki regex tabanlı tokenizer tam olarak bu kuralları uyguluyor (kısaltmalar, iç hyphen'lı kelimeler, para/yüzde, üç nokta):

```python
>>> text = 'That U.S.A. poster-print costs $12.40...'
>>> pattern = r'''(?x)     # set flag to allow verbose regexps
...     (?:[A-Z]\.)+       # abbreviations, e.g. U.S.A.
...   | \w+(?:-\w+)*       # words with optional internal hyphens
...   | \$?\d+(?:\.\d+)?%? # currency and percentages, e.g. $12.40, 82%
...   | \.\.\.             # ellipsis
...   | [][.,;"'?():-_`]   # these are separate tokens; includes ], [
... '''
>>> nltk.regexp_tokenize(text, pattern)
['That', 'U.S.A.', 'poster-print', 'costs', '$12.40', '...']
```

> Kaynak: [NLTK Book, 3. Processing Raw Text — 3.7 Regular Expressions for Tokenizing Text](https://www.nltk.org/book/ch03.html) — Bird, Klein & Loper (NLTK 3)

Hazır word tokenizer (Treebank tarzı kurallar + Punkt) ile:

```python
>>> tokens = word_tokenize(raw)
>>> tokens[:10]
['The', 'Project', 'Gutenberg', 'EBook', 'of', 'Crime', 'and', 'Punishment', ',', 'by']
```

> Kaynak: [NLTK Book, 3. Processing Raw Text — 3.1 Accessing Text from the Web and from Disk](https://www.nltk.org/book/ch03.html) — NLTK 3 (`raw` = Project Gutenberg'den indirilen *Crime and Punishment* metni)

#### What about other languages?

Boşluk ve noktalamaya dayalı kurallar her dilde çalışır mı? **Hayır** — bazı dillerde kelimeler arasında boşluk ya da İngilizce'deki gibi noktalama yoktur.

- **Chinese:** Chinese uses characters (**hanzi**) that can often be divided one-by-one, and each character can carry meaning on its own. Slayttaki örnek: 姚明进入总决赛 — "Yao Ming reaches the finals". Karakter karakter bölmek Çince'de anlamlı bir tokenization olur.

![Çince örnek: 姚明进入总决赛 karakterlerine bölünmesi](../../../NLP/fig/nlpA_chinese_tokens.png)

- **Japanese:** Japanese is more complex. There are no clear boundaries like spaces, and parts of words (particles, conjugations) are written continuously. Örnek cümle "I am studying NLP." Bu tür metin için **word segmentation** gerekir; ama metnin nereden bölüneceğini modellemek kolay değildir.

![Japonca örnek: "I am studying NLP." cümlesi, boşluksuz yazım](../../../NLP/fig/nlpA_japanese_tokens.png)

### Bottom-up tokenizers

LLM'lerin kullandığı yaklaşım: token'lar katı kurallarla önceden tanımlanmaz, **veriden öğrenilir**.

- **LLM tokenizers:** These tokenizers are trained using the data itself. The model "learns" which subwords are most common in a training dataset.
    - Model İngilizce veri setinde "running", "swimming" ve "jumping" gibi fiillerle karşılaşıyorsa, bu kelimelerdeki ortak "ing" kısmını tanır ve "ing"i ayrı bir alt kelime olarak tokenize eder. Böylece yeni bir kelime gördüğünde, örneğin "hiking"i, daha önce öğrendiği parçalarla ("hik" + "ing" gibi) tokenize edebilir.
- **Token learner + token segmenter:** Two components:
    - **Token learner:** identifies the most frequent subwords from the training data.
    - **Token segmenter:** applies these learned subwords to new, unseen (test) data.
    - Bir model "unbelievable", "undeniable" ve "unpredictable" gibi kelimeleri analiz ettiğinde "un" ve "able" alt kelimelerinin sık geçtiğini fark eder. Sonra "unthinkable" gibi yeni bir kelime gördüğünde "un" + "think" + "able" şeklinde tokenize edebilir.
- **Learning subwords:** By analyzing training data, the model identifies frequent subwords, which are then used to break down new words in the test data into familiar components.
    - Model "wonderful", "beautiful", "powerful" gibi kelimelerde ortak olan "ful" kısmını öğrenir. Test verisinde "helpful" kelimesini gördüğünde "help" + "ful" olarak böler. Bu, farklı köklere sahip ama ortak eklerle biten kelimeleri daha verimli işlemeyi sağlar.
- Slayttaki özet: train data'da *newer, higher, stronger* → "x + er" öğrenilir; test'te *lower* → "low + er".
- **Byte-Pair Encoding (BPE)** (Sennrich, Haddow & Birch, 2016): identifies the most frequent pairs of characters or subwords and merges them. This way, words like "newer" or "stronger" can be broken down into common subwords like "er".

> Not: Burada anlatılan, Sennrich et al.'in NLP için uyarladığı karakter tabanlı BPE. GPT-2 ve sonrası **byte-level BPE** kullanır: başlangıç vocabulary'si karakterler yerine 256 byte'tır, böylece hiçbir karakter "unknown" kalmaz.

#### BPE token learner

- **Initial vocabulary:** Start with the vocabulary consisting of all individual characters in the training corpus: $V = \{A, B, C, D, \dots, a, b, c, d, \dots\}$.
- **Repeat:**
    - **Choose the most frequent pair:** Choose the two symbols that are most frequently adjacent in the training corpus (say `A`, `B`). Örn. `l` ve `o`, "low" gibi kelimelerde sık yan yana geliyorsa bu çift seçilir.
    - **Merge:** Add a new merged symbol `AB` to the vocabulary.
    - **Replace:** Replace every adjacent `A` `B` in the corpus with `AB`.
- **Until** $k$ merges have been done. Her iterasyonda vocabulary'ye bir yeni token eklenir; $k$ bir hyperparameter'dır (vocabulary boyutunu belirler).

![BPE token learner algoritması (Jurafsky & Martin)](../../../NLP/fig/nlpA_bpe_algorithm.png)

![Sennrich et al.'in orijinal BPE kodu (Algorithm 1) ve {low, lowest, newer, wider} sözlüğünden öğrenilen ilk merge'ler (Figure 1)](../../../NLP/fig/nlpA_paper_sennrich2016_alg1_fig1.png)

> Figür: Sennrich, Haddow & Birch (2016), *Neural Machine Translation of Rare Words with Subword Units*, Algorithm 1 ve Figure 1 — [ACL Anthology P16-1162](https://aclanthology.org/P16-1162/)

Paper'daki algoritma yukarıdaki pseudo-code'un birebir Python hâli: `get_stats` komşu sembol çiftlerini kelime frekansıyla ağırlıklandırarak sayıyor, `merge_vocab` en sık çifti her kelimede tek sembole birleştiriyor. Altındaki tabloda `·` end-of-word sembolü (kodda `</w>`); öğrenilen ilk merge'ler `r·`, `lo`, `low`, `er·`. Bu merge'lerle görülmemiş *lower* kelimesi `low er·` olarak bölünüyor — aşağıdaki segmenter örneğiyle aynı sonuç.

#### BPE addendum

- **Space-separated tokens:** Most subword algorithms are run *inside* space-separated tokens — önce metin boşluklardan kelimelere ayrılır, merge'ler kelime sınırını aşmaz.
- **End-of-word symbol:** To preserve word boundaries, we first add a special end-of-word symbol `_` (slaytta `__`) before each space. Böylece "er" ile kelime sonundaki "er_" farklı token'lar olur.
- **Separate into letters:** Then each word is split into its letters: "cat" → `['c', 'a', 't', '_']`.

#### Worked example

**Original corpus** (Jurafsky & Martin):

```text
low low low low low lowest lowest newer newer newer newer newer newer wider wider wider new new
```

Kelime frekansları ve end-of-word token eklenmiş hâli:

| Count | Word (harflerine ayrılmış) |
|---|---|
| 5 | `l o w _` |
| 2 | `l o w e s t _` |
| 6 | `n e w e r _` |
| 3 | `w i d e r _` |
| 2 | `n e w _` |

**Initial vocabulary:** `{_, d, e, i, l, n, o, r, s, t, w}`

**Merge 1 — `e r` → `er`:** `e r` yan yana 6 (newer) + 3 (wider) = 9 kez geçiyor, en sık çift bu.

- `n e w e r _` → `n e w er _`, `w i d e r _` → `w i d er _`
- Vocabulary: `{_, d, e, i, l, n, o, r, s, t, w, er}`

**Merge 2 — `er _` → `er_`:** yine 9 kez.

- `n e w er_`, `w i d er_`
- Vocabulary: `{_, d, e, i, l, n, o, r, s, t, w, er, er_}`

**Merge 3 — `n e` → `ne`:** 6 (newer) + 2 (new) = 8 kez.

- `new_` → `ne w _`, `newer_` → `ne w er_`
- Vocabulary: `{..., er, er_, ne}`

**Sonraki merge'ler** (slayttaki tablo):

| Merge | Etkisi | Yeni token |
|---|---|---|
| `(ne, w)` | `new _`, `new er_` | `new` |
| `(l, o)` | `lo w _`, `lo w e s t _` | `lo` |
| `(lo, w)` | `low _`, `low e s t _` | `low` |
| `(new, er_)` | `newer_` tek token | `newer_` |
| `(low, _)` | `low_` tek token | `low_` |

![BPE: sonraki merge'ler ve büyüyen vocabulary](../../../NLP/fig/nlpA_bpe_next_merges.png)

Final vocabulary: `{_, d, e, i, l, n, o, r, s, t, w, er, er_, ne, new, lo, low, newer_, low_}`. Further merges continue in the same way until $k$ merges are done; each merge adds exactly one new token.

#### BPE token segmenter algorithm

On the test data, run each merge learned from the training data:

- **Greedily**, **in the order we learned them**.
- Test frequencies don't play a role — test verisindeki frekanslar önemsiz, sadece öğrenilmiş merge listesi aynen uygulanır.
- So: merge every `e r` to `er`, then merge `er _` to `er_`, then `n e` → `ne`, etc.

**Examples:**

- Test token `n e w e r _`: `e r` → `er`, `er _` → `er_`, `n e` → `ne`, `ne w` → `new`, `new er_` → `newer_`. Sonuç: **"newer_" tek token** (tam kelime olarak tokenize edilir).
- Test token `l o w e r _`: `e r` → `er`, `er _` → `er_`, `l o` → `lo`, `lo w` → `low`. Ama `(low, er_)` diye bir merge öğrenilmedi, bu yüzden sonuç **iki token: `low er_`**.

#### Properties of BPE tokens

- **Frequent words:** BPE tokens usually include whole, frequent words — "the", "is", "new" gibi yaygın kelimeler tek token olarak kalır.
- **Frequent subwords:** Less frequent words are broken down into frequent subwords, which are often **morphemes** like *-est* or *-er*.
- **Morpheme:** the smallest meaning-bearing unit of a language. *unlikeliest* has 3 morphemes:
    - **un-**: a prefix meaning "not",
    - **likely**: the base word,
    - **-est**: a suffix indicating the superlative form.
- BPE, morpheme sınırlarını garanti etmez; sadece frekansa bakar. Sık geçen parçalar çoğu zaman morpheme'lere denk geldiği için "morpheme'e benzer" token'lar çıkar.

#### Tokenizer try (sınıf alıştırması)

- <https://huggingface.co/spaces/Xenova/the-tokenizer-playground> adresinde farklı tokenizer'larla birkaç cümle dene: İngilizce, Türkçe ya da başka bir dil.
- Hocanın gözlemi: "I'm John" düzgün tokenize ediliyor ama "I'm Dilara" edilmiyor — İngilizce ağırlıklı veride görülmemiş isimler parçalara bölünür. Kendi ismini dene.
- Türkçe metinler genelde İngilizce'ye göre çok daha fazla token'a bölünür (vocabulary İngilizce ağırlıklı öğrenildiği için).

#### Kod: BPE'yi sıfırdan eğitmek (Hugging Face LLM Course)

Aşağıdaki kod, yukarıdaki learner'ın birebir uygulaması. `word_freqs` (kelime → frekans) GPT-2 pre-tokenizer'ı ile çıkarılmış küçük bir corpus'tan geliyor; `Ġ` GPT-2'nin "öncesinde boşluk var" işaretidir (bizim `_` end-of-word sembolünün kelime başı versiyonu).

```python
def compute_pair_freqs(splits):
    pair_freqs = defaultdict(int)
    for word, freq in word_freqs.items():
        split = splits[word]
        if len(split) == 1:
            continue
        for i in range(len(split) - 1):
            pair = (split[i], split[i + 1])
            pair_freqs[pair] += freq
    return pair_freqs
```

```python
def merge_pair(a, b, splits):
    for word in word_freqs:
        split = splits[word]
        if len(split) == 1:
            continue

        i = 0
        while i < len(split) - 1:
            if split[i] == a and split[i + 1] == b:
                split = split[:i] + [a + b] + split[i + 2 :]
            else:
                i += 1
        splits[word] = split
    return splits
```

Training loop — vocabulary 50 token'a ulaşana kadar en sık çifti merge et:

```python
vocab_size = 50

while len(vocab) < vocab_size:
    pair_freqs = compute_pair_freqs(splits)
    best_pair = ""
    max_freq = None
    for pair, freq in pair_freqs.items():
        if max_freq is None or max_freq < freq:
            best_pair = pair
            max_freq = freq
    splits = merge_pair(*best_pair, splits)
    merges[best_pair] = best_pair[0] + best_pair[1]
    vocab.append(best_pair[0] + best_pair[1])
```

Token segmenter — öğrenilen merge'leri **öğrenildiği sırayla** yeni metne uygular:

```python
def tokenize(text):
    pre_tokenize_result = tokenizer._tokenizer.pre_tokenizer.pre_tokenize_str(text)
    pre_tokenized_text = [word for word, offset in pre_tokenize_result]
    splits = [[l for l in word] for word in pre_tokenized_text]
    for pair, merge in merges.items():
        for idx, split in enumerate(splits):
            i = 0
            while i < len(split) - 1:
                if split[i] == pair[0] and split[i + 1] == pair[1]:
                    split = split[:i] + [merge] + split[i + 2 :]
                else:
                    i += 1
            splits[idx] = split

    return sum(splits, [])
```

```python
tokenize("This is not a token.")
```

```text
['This', 'Ġis', 'Ġ', 'n', 'o', 't', 'Ġa', 'Ġtoken', '.']
```

> Kaynak: [Hugging Face LLM Course, Chapter 6.5 — Byte-Pair Encoding tokenization](https://huggingface.co/learn/llm-course/chapter6/5) — `transformers` + GPT-2 pre-tokenizer (tam kod: corpus, `word_freqs`, `splits`, `vocab` tanımları sayfada)

"not" kelimesi merge'lerde hiç öğrenilmediği için harflerine bölünüyor; "token" ise tek parça. Bu, segmenter'ın "low er_" örneğinin aynısı.

Üretimde kullanılan, eğitilmiş bir tokenizer'ı yüklemek (Rust tabanlı `tokenizers` kütüphanesi):

```python
from tokenizers import Tokenizer

# Download and cache tokenizer.json from the Hugging Face Hub
tokenizer = Tokenizer.from_pretrained("Qwen/Qwen3-0.6B")

# Compile the configuration into a fast, read-only tokenizer
compiled = tokenizer.compile()
```

```python
# If you only want the human-readable token strings
tokens = compiled.tokenize("Hello, world!")
print(tokens)  # ['Hello', ',', 'Ġworld', '!']
```

> Kaynak: [Hugging Face Tokenizers — Quicktour](https://huggingface.co/docs/tokenizers/quicktour) — `huggingface/tokenizers` (güncel sürüm; `compile()` API'si yeni sürümlerde geldi, eski sürümlerde `tokenizer.encode(...)` doğrudan çağrılır)

### Lemmatization

- **Lemma:** "a form of a word that appears as an entry in a dictionary and is used to represent all the other possible forms." — Cambridge Dictionary.
- Lemmatization is the process of converting tokens to their base / dictionary form. Different inflected forms of a word are treated as the same token: *cats* and *cat* → *cat*.
- Altında **morphological parsing** yatar: kelimeyi **stem + affixes** olarak çözümlemek.
- Örnekler (slayt):
    - *She is running* → *She be run*
    - *I ate an apple* → *I eat a apple*
- **What about Turkish?** Too many affixes. Türkçe gibi zengin morfolojili (agglutinative) dillerde bir kelime çok sayıda ek alabilir, bu yüzden morphological parsing ve lemmatization karmaşıktır.

**Uygarlaştıramadıklarımızdanmışsınızcasına** — "(behaving) as if you are among those whom we could not civilize":

| Morpheme | Anlamı |
|---|---|
| Uygar | 'civilized' |
| +laş | 'become' |
| +tır | 'cause' |
| +ama | 'not able' |
| +dık | 'past' |
| +lar | 'plural' |
| +ımız | 'p1pl' (1. çoğul şahıs iyelik) |
| +dan | 'abl' (ablative, -den hâli) |
| +mış | 'past' (evidential) |
| +sınız | '2pl' |
| +casına | 'as if' |

In such languages, morphological parsing (breaking down stems and affixes) becomes essential to identify the lemma correctly — challenging but essential for NLP in morphologically rich languages. (Türkçe morfolojiye Week 7'de geri dönülüyor: FST'ler, Sak et al.)

NLTK ile WordNet lemmatizer (POS verilmezse her kelimeyi isim varsayar; "lying", "distributing" bu yüzden değişmiyor):

```python
>>> wnl = nltk.WordNetLemmatizer()
>>> [wnl.lemmatize(t) for t in tokens]
['DENNIS', ':', 'Listen', ',', 'strange', 'woman', 'lying', 'in', 'pond',
'distributing', 'sword', 'is', 'no', 'basis', 'for', 'a', 'system', 'of',
'government', '.', 'Supreme', 'executive', 'power', 'derives', 'from', 'a',
'mandate', 'from', 'the', 'mass', ',', 'not', 'from', 'some', 'farcical',
'aquatic', 'ceremony', '.']
```

> Kaynak: [NLTK Book, 3. Processing Raw Text — 3.6 Normalizing Text (Lemmatization)](https://www.nltk.org/book/ch03.html) — NLTK 3

### Stemming

- Another step of normalization; the **"lazy" alternative to lemmatization**.
- Chop off the affixes of the words with **simpler rules** — sözlüğe bakmaz, kelimenin sonundaki ekleri kurallarla keser.
- This process is more superficial and the result can be grammatically incorrect (sözlükte olmayan bir kök çıkabilir: "happiness" → "happi"). Ama hızlıdır.
- **Porter Stemmer sample rules** (Porter, 1980):

| Kural | Örnek |
|---|---|
| ATIONAL → ATE | relational → relate |
| ING → ε (stem'de sesli harf varsa) | motoring → motor |
| SSES → SS | grasses → grass |

NLTK'da Porter ve Lancaster stemmer'ları ("Lancaster" daha agresif keser):

```python
>>> raw = """DENNIS: Listen, strange women lying in ponds distributing swords
... is no basis for a system of government.  Supreme executive power derives from
... a mandate from the masses, not from some farcical aquatic ceremony."""
>>> tokens = word_tokenize(raw)
```

```python
>>> porter = nltk.PorterStemmer()
>>> lancaster = nltk.LancasterStemmer()
>>> [porter.stem(t) for t in tokens]
['denni', ':', 'listen', ',', 'strang', 'women', 'lie', 'in', 'pond',
'distribut', 'sword', 'is', 'no', 'basi', 'for', 'a', 'system', 'of', 'govern',
'.', 'suprem', 'execut', 'power', 'deriv', 'from', 'a', 'mandat', 'from',
'the', 'mass', ',', 'not', 'from', 'some', 'farcic', 'aquat', 'ceremoni', '.']
>>> [lancaster.stem(t) for t in tokens]
['den', ':', 'list', ',', 'strange', 'wom', 'lying', 'in', 'pond', 'distribut',
'sword', 'is', 'no', 'bas', 'for', 'a', 'system', 'of', 'govern', '.', 'suprem',
'execut', 'pow', 'der', 'from', 'a', 'mand', 'from', 'the', 'mass', ',', 'not',
'from', 'som', 'farc', 'aqu', 'ceremony', '.']
```

> Kaynak: [NLTK Book, 3. Processing Raw Text — 3.6 Normalizing Text (Stemmers)](https://www.nltk.org/book/ch03.html) — NLTK 3

Lemmatizer çıktısıyla karşılaştır: stemmer "strang", "basi", "ceremoni" gibi sözlükte olmayan kökler üretiyor; lemmatizer ise "women" → "woman" gibi düzensiz çoğulu doğru çözüyor (stemmer bunu yapamıyor).

### Lemmatization vs Stemming

| | Lemmatization | Stemming |
|---|---|---|
| Dayanak | Dictionary-based (sözlük + morfolojik analiz) | Rule-based (ek kesme kuralları) |
| Çıktı | Gerçek kelime (lemma): *ate* → *eat* | Kök olmayabilir: *happiness* → *happi* |
| Gereken analiz | Full lemmatization might require sophisticated analysis — POS tagging + multiple affix extraction | Basit kurallar |
| Doğruluk | Kelimeleri daha doğru gruplar | Less accurate in grouping words (yanlış gruplayabilir) |
| Hız | Daha yavaş | Daha hızlı |

### Sentence Segmentation

Sentence segmentation is the step where the goal is to determine the boundaries between sentences.

- **Deciding the boundary of the sentences:** identifying where one sentence ends and another begins. İnsan bunu noktalamaya bakarak sezgisel yapar; makine için daha sofistike işlem gerekir.
- **Punctuation such as `.`, `?`, `!`:** Sentences are typically separated by these marks. Good indicators, but not always sufficient.
- **However, not every "." is a sentence-ender:** periods in abbreviations ("Dr.", "Prof.") or decimal numbers ("5.99") do not end a sentence.
- **Abbreviations dictionary:** to differentiate abbreviations vs. sentence-ender "."s, systems often use an abbreviation dictionary (ya da Punkt gibi kısaltmaları veriden öğrenen bir model — Kiss & Strunk, 2006).
- **Practical use:** Sentence boundaries are critical for text summarization, translation and question answering. Segmentation errors lead to incorrect interpretation of the text.

NLTK'nın Punkt tabanlı `sent_tokenize`'ı:

```python
>>> text = nltk.corpus.gutenberg.raw('chesterton-thursday.txt')
>>> sents = nltk.sent_tokenize(text)
>>> pprint.pprint(sents[79:89])
['"Nonsense!"',
 'said Gregory, who was very rational when anyone else\nattempted paradox.',
 '"Why do all the clerks and navvies in the\n'
 'railway trains look so sad and tired, so very sad and tired?',
 'I will\ntell you.',
 'It is because they know that the train is going right.',
 'It\n'
 'is because they know that whatever place they have taken a ticket\n'
 'for that place they will reach.',
 'It is because after they have\n'
 'passed Sloane Square they know that the next station must be\n'
 'Victoria, and nothing but Victoria.',
 'Oh, their wild rapture!',
 'oh,\n'
 'their eyes like stars and their souls again in Eden, if the next\n'
 'station were unaccountably Baker Street!"',
 '"It is you who are unpoetical," replied the poet Syme.']
```

> Kaynak: [NLTK Book, 3. Processing Raw Text — 3.8 Segmentation](https://www.nltk.org/book/ch03.html) — NLTK 3 (Punkt verisine bağlı; yeni NLTK sürümlerinde çıktı biraz farklı olabilir)

İlk iki elemana dikkat: `"Nonsense!"` ile `said Gregory, ...` iki ayrı "cümle" sayılmış — ünlem tırnak içinde olduğu için segmenter hata yapıyor. "Her noktalama cümle sonu değildir" probleminin canlı örneği.

### Text normalization — genel ders

- Important step for text analysis and NLP tools.
- **Lots of decisions to make!** (lowercase mı, hyphen, clitic, stemming mi lemmatization mı, emoji ne olacak...)
- **Documenting every step is essential for reproducibility and credibility of the results.**

### Sık yapılan hatalar / sınav tuzakları

- BPE segmenter test verisindeki frekanslara **bakmaz**; training'de öğrenilen merge'leri **aynı sırayla** uygular. "Test'te en sık çifti birleştirir" yanlış.
- "l o w e r _" → "low er_" olmasının sebebi `low` merge'ünün olmaması değil, **`(low, er_)` merge'ünün öğrenilmemiş olması**dır.
- BPE'de vocabulary boyutu = başlangıç karakter sayısı + $k$ (merge sayısı). Örnekte 11 + 8 = 19.
- End-of-word sembolü `_` olmadan "er" (kelime ortası, örn. "eraser") ile "er_" (kelime sonu, karşılaştırma eki) ayırt edilemez.
- Lemmatization dictionary-based, stemming rule-based. "Stemming daha doğru" yanlış; stemming daha **hızlı**, lemmatization daha **doğru**.
- WordNet lemmatizer'a POS vermezsen fiilleri isim gibi işler: `lemmatize("running")` → "running"; `lemmatize("running", pos="v")` → "run".
- Sentence segmentation'da "." tek başına yeterli değil: kısaltma (Dr., Ph.D.) ve ondalık sayılar (5.99) tuzak.

### Endüstride

- Modern LLM pipeline'larında kural tabanlı tokenization yerine **subword tokenizer'lar** kullanılır: BPE (GPT ailesi, byte-level), WordPiece (BERT), Unigram LM / SentencePiece (T5, Llama'nın ilk sürümleri). Kütüphaneler: Hugging Face `tokenizers`, `sentencepiece`, `tiktoken`.
- Klasik pipeline'larda (arama, sınıflandırma) spaCy (`nlp(text)` → token, lemma, sentence) ve NLTK yaygın. Türkçe için Zemberek, TRmorph gibi morfolojik analizörler kullanılır.
- Arama motorları (Elasticsearch/OpenSearch, PostgreSQL full-text search) indekslerken stemming uygular: PostgreSQL `to_tsvector('english', ...)` Snowball stemmer kullanır.
- Token sayısı LLM API'lerinde maliyeti ve context window'u belirler; aynı metin Türkçe'de genelde daha fazla token tutar.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft). Chapter 2 "Words and Tokens" (eski taslakta "Regular Expressions, Text Normalization, Edit Distance"). <https://web.stanford.edu/~jurafsky/slp3/>
- Sennrich, R., Haddow, B. & Birch, A. (2016). Neural Machine Translation of Rare Words with Subword Units. *ACL 2016*. <https://aclanthology.org/P16-1162/>
- Gage, P. (1994). A New Algorithm for Data Compression. *C Users Journal* 12(2). (BPE'nin orijinal sıkıştırma algoritması; açık erişim linki yok.)
- Porter, M. F. (1980). An algorithm for suffix stripping. *Program* 14(3), 130–137. Yazarın sayfası: <https://tartarus.org/martin/PorterStemmer/>
- Kiss, T. & Strunk, J. (2006). Unsupervised Multilingual Sentence Boundary Detection. *Computational Linguistics* 32(4). <https://aclanthology.org/J06-4003/>
- Bird, S., Klein, E. & Loper, E. *Natural Language Processing with Python*, Chapter 3 "Processing Raw Text". <https://www.nltk.org/book/ch03.html>
- Hugging Face LLM Course, Chapter 6.5 "Byte-Pair Encoding tokenization". <https://huggingface.co/learn/llm-course/chapter6/5>
- Tokenizer playground: <https://huggingface.co/spaces/Xenova/the-tokenizer-playground>
