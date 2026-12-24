---
course: NLP
course_title: "Natural Language Processing"
title: "Week 2 — Text Cleaning, Stopwords and Spellcheckers"
language: tr
source: NLP/04_week2_text_cleaning.md
covers:
  - "Text cleaning neden gerekir: her token eşit derecede bilgi taşımaz."
  - "Stopwords: hazır listeler (NLTK) ve domain'e özel stopword listesi oluşturma."
  - "Silinecek diğer bilgiler (URL, HTML tag, username) ve bunlar için regex'ler."
  - "Emoji/emoticon ve informal dil (slang, kısaltma) ile başa çıkmak."
  - "Spellchecker'lar ve edit distance'a giriş."
sections:
  - {line: 36, title: "Text Cleaning"}
  - {line: 46, title: "Stopwords"}
  - {line: 109, title: "Other information to remove"}
  - {line: 140, title: "Emojis and emoticons"}
  - {line: 176, title: "Informal text conversion"}
  - {line: 193, title: "Text cleaning — when and how much?"}
  - {line: 199, title: "Spellcheckers"}
  - {line: 267, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 275, title: "Endüstride"}
  - {line: 282, title: "Kaynaklar"}
---

## Week 2 — Text Cleaning, Stopwords and Spellcheckers

**Bu bölümde:**

- Text cleaning neden gerekir: her token eşit derecede bilgi taşımaz.
- Stopwords: hazır listeler (NLTK) ve domain'e özel stopword listesi oluşturma.
- Silinecek diğer bilgiler (URL, HTML tag, username) ve bunlar için regex'ler.
- Emoji/emoticon ve informal dil (slang, kısaltma) ile başa çıkmak.
- Spellchecker'lar ve edit distance'a giriş.

### Text Cleaning

Text cleaning is another crucial step in pre-processing text data, ensuring that the data is well-prepared for the specific task.

- **Another step of pre-processing the data for given tasks:** After tokenization or other normalization steps, text cleaning removes or modifies elements that are irrelevant to the task at hand. Common actions: removing stopwords ("the", "and", "is"), stripping special characters, handling URLs or HTML tags.
- **Not every token is uniformly informative:** Some tokens are highly informative (nouns or verbs related to the topic), while others, like articles or prepositions, may not add much value. Retaining only the most informative tokens can significantly improve the quality of the analysis or the model.
- **Focusing on informative tokens will increase the performance:** Eliminating noise makes models faster and more accurate, since they focus on the data that truly impacts the task's outcome. Bu özellikle büyük dataset'lerde önemli.
- **Limited processing power — might need to cut some data:** When memory or CPU is limited, you may need to reduce data size by removing less useful parts, without losing too much valuable information.
- **Practical use:** By cleaning text, NLP systems become faster, more focused and less bogged down by irrelevant data — sentiment analysis, document classification, machine translation gibi uygulamalarda sonuç iyileşir.

### Stopwords

Stopwords are common words in a language that are essential for sentence construction but typically don't add much meaning for tasks like text analysis.

- **We saw how 'the', 'a', 'an', etc. dominate the corpora** (Week 1, Zipf's Law): bu kelimeler frekans olarak metni domine eder ama anlama çok az katkı yapar.
- **However, these are usually not very informative:** "the" olsa da olmasa da cümlenin ana anlamı genelde değişmez. Bu kelimeleri tutmak sonuçları kalabalıklaştırabilir ve işlemeyi yavaşlatır.
- **Stopwords — a list of insignificant words to be removed from a text.** Örnek: "the quick brown fox jumps over the lazy dog" → stopword'ler silinince "quick brown fox jumps lazy dog" — asıl bilgi hâlâ duruyor.
- **NLTK has stopword lists for many languages** (dersin kullandığı sürümde 29 dil; liste NLTK sürümüyle büyüyor, Türkçe de var).
- **Practical use:** Removing stopwords can make text classification models faster and more accurate by reducing noise.

NLTK'daki İngilizce stopword listesi ve bir metindeki "içerik kelimesi" oranı:

```python
>>> from nltk.corpus import stopwords
>>> stopwords.words('english')
['i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours',
'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers',
'herself', 'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves',
'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are',
'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does',
'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until',
'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against', 'between', 'into',
'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down',
'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here',
'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more',
'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so',
'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', 'should', 'now']
```

```python
>>> def content_fraction(text):
...     stopwords = nltk.corpus.stopwords.words('english')
...     content = [w for w in text if w.lower() not in stopwords]
...     return len(content) / len(text)
...
>>> content_fraction(nltk.corpus.reuters.words())
0.7364374824583169
```

> Kaynak: [NLTK Book, 2. Accessing Text Corpora and Lexical Resources — 4.1 Wordlist Corpora](https://www.nltk.org/book/ch02.html) — NLTK 3

Listede **"not", "no", "nor"** da var. Sentiment analysis'te bunları silersen "not good" → "good" olur; bu yüzden hazır listeyi körü körüne kullanma (aşağıdaki "Task-dependent removal" maddesi).

#### Creating your own stopword list

Standart stopword'ler ("the", "a", "is") dışında, dataset'in domain'ine göre sık geçen ama göreve katkısı olmayan kelimeler de olabilir.

- **Depending on your dataset domain, you might want to remove certain words from processing.** Words that appear very often in a domain but don't add meaning for the task should go.
    - **Customer service** = [help, DM, please, thanks, ...] — müşteri hizmetleri mesajlarının neredeyse hepsinde geçer, sınıflandırmada ayırt edici değildir.
    - **Birthday celebrations** = [happy, birthday, belated, congratulations, ...] — doğum günü tweet'lerinde her mesajda var, bilgi taşımaz.
- **You can easily add your own words to the stopword list:** NLTK, spaCy gibi kütüphaneler listeyi özelleştirmeye izin verir.

```python
from nltk.corpus import stopwords

custom = set(stopwords.words("english")) | {"help", "dm", "please", "thanks"}
custom -= {"not", "no", "nor"}          # sentiment için negation'ları geri al
tokens = ["please", "dm", "me", "the", "order", "is", "not", "here"]
print([t for t in tokens if t not in custom])   # ['order', 'not']
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### Other information to remove

- **URLs:** Typically irrelevant for most tasks, noisy; often removed.
- **HTML tags:** When extracting text from web pages, tags like `<div>` or `<a>` don't contribute to meaning.
- **Usernames in social media data:** In tasks like sentiment analysis, usernames (`@username`) don't carry meaning and can be excluded (ayrıca anonimleştirme/privacy için de silinir).
- **Emojis – emoticons:** Depending on the task, emojis may add or detract value. For sentiment analysis they are useful; for more formal tasks they might be removed.
- **Why it's important:** Removing these elements helps focus on the actual content and improves model accuracy by reducing noise.

#### Pattern matching to remove

| Ne? | Regex | Açıklama |
|---|---|---|
| URLs | `https?:\/\/\S+\|www\.\S+` | `http://` veya `https://` ile başlayıp boşluğa kadar giden her şey, ya da `www.` ile başlayan |
| HTML tags | `<.*?>` | `<` ile başlar, **lazy** `.*?` ile ilk `>`'de durur |
| Usernames | `@\w{1,15}` | `@` + 1–15 word karakteri (Twitter/X kullanıcı adı en fazla 15 karakter) |

- HTML regex'inde lazy quantifier şart: `<.*>` greedy olduğu için `<b>bold</b>` içindeki her şeyi (metin dahil) yutar.
- Notta username için `^@[\w\_]{1,15}` yazıyor: `^` yüzünden sadece string'in **başındaki** mention'ı yakalar ("thanks @ali" içindekini kaçırır); `\_` gereksiz çünkü `\w` zaten `_` içerir. Cümle içindeki tüm mention'lar için `@\w{1,15}` kullan.

```python
import re

tweet = "@ali check this <b>deal</b> https://t.co/abc123 or www.site.com thanks @veli_42"
tweet = re.sub(r"https?:\/\/\S+|www\.\S+", "", tweet)   # URLs
tweet = re.sub(r"<.*?>", "", tweet)                      # HTML tags
tweet = re.sub(r"@\w{1,15}", "", tweet)                  # usernames
print(" ".join(tweet.split()))                           # 'check this deal or thanks'
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. (`re.sub` kullanımı için: [Python re docs](https://docs.python.org/3/library/re.html#re.sub))

### Emojis and emoticons

- **Removing emojis is difficult:** Emojis have many variations (skin tone, ZWJ birleşimleri, variation selector) and are constantly evolving.
- **Variety and emerging uses:** New emojis are added every year, and the way people use them changes, especially on social media, where they add emotional context.
- **Regex for removal:** A regex over the Unicode ranges of emoji blocks can remove them (derste Python kodu gösterildi). Ama aralık listesi her yeni Unicode sürümünde eskir — bu yüzden pratikte güncel emoji veritabanını kullanan bir kütüphane tercih edilir.
- **Why it's important:** In social media or informal communication, emojis contribute to the overall sentiment.
- **Informative uses:** Emojis and emoticons are crucial in studies like sentiment analysis, identity research and social media analysis — metinle ifade edilmesi zor duygu ve tonu taşırlar.
- **Emoji converters:** Converting emojis into their textual equivalents helps keep their meaning during analysis. For example:
    - 😂 → face with tears of joy
    - 😅 → grinning face with sweat
    - 😱 → face screaming in fear

`emoji` paketiyle emoji → metin (demojize) ve emoji silme:

```python
>>> import emoji
>>> print(emoji.emojize('Python is :thumbs_up:'))
Python is 👍
>>> print(emoji.emojize('Python is :thumbsup:', language='alias'))
Python is 👍
>>> print(emoji.demojize('Python is 👍'))
Python is :thumbs_up:
```

> Kaynak: [carpedm20/emoji — README.rst, Example](https://github.com/carpedm20/emoji/blob/d5d59d591f8590ada989f0bdf31603b3fe84e103/README.rst) — `emoji` paketi (Türkçe için `language='tr'` de destekleniyor)

```python
>>> emoji.replace_emoji('Python is 👍', replace='')
'Python is '

>>> emoji.replace_emoji('Python is 👍', replace='👎')
'Python is 👎'
```

> Kaynak: [carpedm20/emoji — docs/index.rst, Replacing and removing emoji](https://github.com/carpedm20/emoji/blob/d5d59d591f8590ada989f0bdf31603b3fe84e103/docs/index.rst#L217-L228) — `emoji` paketi

### Informal text conversion

- **Dealing with slang / informal language:** Besides emojis, informal abbreviations ("LOL", "BRB", "IMHO") are everywhere in digital communication.
- These should be normalized to their full forms (LOL = laughing out loud) for proper analysis.
- A regex or **dictionary-based mapping** can identify and replace these informal terms. (Week 1'deki "ijbol" / "rofl" örneğini hatırla: bu sözlük de zamanla eskir, güncel tutulmalı.)

```python
import re

slang = {"lol": "laughing out loud", "brb": "be right back", "imho": "in my humble opinion"}
pattern = re.compile(r"\b(" + "|".join(slang) + r")\b", flags=re.IGNORECASE)
print(pattern.sub(lambda m: slang[m.group(0).lower()], "IMHO that was great lol"))
# in my humble opinion that was great laughing out loud
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### Text cleaning — when and how much?

- **Normalization step:** Text cleaning is part of normalizing the data to prepare it for analysis or ML.
- **Typically after tokenization:** usually done after the text is split into tokens. But not always — part-of-speech tagging, for example, may need punctuation and function words left in, because they carry useful information.
- **Task-dependent removal:** What to remove (punctuation, stopwords, emojis, ...) depends heavily on the task. In sentiment analysis, "!", ":)" or "not" carry meaning and shouldn't be removed; in topic classification they may be irrelevant.

### Spellcheckers

- **Typos are common:** in social media, chat logs or chatbot inputs typos are frequent.
- **Separate words for the same meaning:** typos create different word forms ("recieve", "receive") that mean the same thing — vocabulary şişer, sparsity artar.
- **Spellchecking libraries** exist to detect and fix these errors (ör. Peter Norvig'in spellchecker'ı, `pyspellchecker`, SymSpell).
- **How does a spellchecker work?** Typically with **edit distance**: which dictionary word is closest to what the user typed?
- **Edit distance:** the minimum number of changes (insertion, deletion, substitution) needed to transform one word into another. Bir sonraki bölümde (Week 3) ayrıntılı.

Peter Norvig'in kısa spellchecker'ı (slaytlardaki "further resources"tan): edit distance 1 ve 2'deki adayları üretir, sözlükte olanlar arasından corpus'ta en sık geçeni seçer.

```python
import re
from collections import Counter

def words(text): return re.findall(r'\w+', text.lower())

WORDS = Counter(words(open('big.txt').read()))

def P(word, N=sum(WORDS.values())): 
    "Probability of `word`."
    return WORDS[word] / N

def correction(word): 
    "Most probable spelling correction for word."
    return max(candidates(word), key=P)

def candidates(word): 
    "Generate possible spelling corrections for word."
    return (known([word]) or known(edits1(word)) or known(edits2(word)) or [word])

def known(words): 
    "The subset of `words` that appear in the dictionary of WORDS."
    return set(w for w in words if w in WORDS)

def edits1(word):
    "All edits that are one edit away from `word`."
    letters    = 'abcdefghijklmnopqrstuvwxyz'
    splits     = [(word[:i], word[i:])    for i in range(len(word) + 1)]
    deletes    = [L + R[1:]               for L, R in splits if R]
    transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R)>1]
    replaces   = [L + c + R[1:]           for L, R in splits if R for c in letters]
    inserts    = [L + c + R               for L, R in splits for c in letters]
    return set(deletes + transposes + replaces + inserts)

def edits2(word): 
    "All edits that are two edits away from `word`."
    return (e2 for e1 in edits1(word) for e2 in edits1(e1))
```

```python
>>> correction('speling')
'spelling'

>>> correction('korrectud')
'corrected'
```

> Kaynak: [Peter Norvig, How to Write a Spelling Corrector](https://norvig.com/spell-correct.html) — `big.txt` sayfadan indirilen ~1M kelimelik corpus

- `edits1` = Levenshtein'ın 3 operasyonu (delete, replace = substitution, insert) + **transpose** (iki komşu harfin yer değiştirmesi; Damerau-Levenshtein).
- `P(word)` bir **unigram language model** — Week 4'te göreceğimiz MLE: kelimenin sayısı / toplam kelime sayısı.

![Noisy channel modeli: doğru kelime gürültülü bir kanaldan geçip yazım hatasına dönüşüyor; decoder olası doğru kelime hipotezlerini üretip en olasısını seçiyor](../../../NLP/fig/nlpA_book_slp3_figD_1.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure D.1 — [Appendix D "Spelling Correction and the Noisy Channel" PDF](https://web.stanford.edu/~jurafsky/slp3/D.pdf)

Norvig'in corrector'ı bu modelin sadeleştirilmiş hâli: decoder'ın ürettiği hipotezler `edits1`/`edits2` adayları, seçim ise `P(word)` (language model) ile yapılıyor. Tam noisy channel modelinde buna bir de hata olasılığı $P(x \mid w)$ (channel/error model) eklenir: $\hat{w} = \operatorname{argmax}_{w} P(x \mid w)\, P(w)$.

### Sık yapılan hatalar / sınav tuzakları

- Stopword silme her görevde iyi değildir: sentiment'te "not", "no" silinirse anlam tersine döner; POS tagging ve parsing'de function word'ler gerekli.
- HTML tag regex'i `<.*?>` (lazy); `<.*>` greedy olup aradaki metni de siler.
- `^@\w+` sadece string başındaki mention'ı yakalar; `^` anchor'ını cümle içi eşleşmede kullanma.
- Emoji silmek her zaman doğru değil: sosyal medya sentiment'inde emoji en güçlü sinyallerden biri olabilir — silmek yerine `demojize` ile metne çevirmeyi düşün.
- Text cleaning adımlarını belgelemezsen sonuçlar reproduce edilemez (Week 2'nin ana mesajı).

### Endüstride

- Temizlik pipeline'ları genelde regex + kütüphane kombinasyonu: `re`, `emoji`, `ftfy` (bozuk Unicode düzeltme), `BeautifulSoup` / `trafilatura` (HTML'den metin çıkarma), `unicodedata.normalize` (NFC/NFKC).
- spaCy'de her token'ın `is_stop`, `like_url`, `like_email`, `is_punct` gibi hazır özellikleri var; kural yazmadan filtrelenebilir.
- Transformer tabanlı modellerde (BERT, LLM) stopword silme ve stemming **genelde yapılmaz**: model bağlamı kendisi öğrenir ve silinen kelimeler bilgi kaybına yol açar. Klasik bag-of-words / TF-IDF modellerinde ise hâlâ faydalıdır.
- Kullanıcı adı, e-posta, telefon gibi alanları silmek aynı zamanda **PII anonymization** adımıdır (GDPR/KVKK).

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft). Chapter 2 "Words and Tokens". <https://web.stanford.edu/~jurafsky/slp3/>
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft). Appendix D "Spelling Correction and the Noisy Channel". <https://web.stanford.edu/~jurafsky/slp3/D.pdf>
- Bird, S., Klein, E. & Loper, E. *Natural Language Processing with Python*, Chapter 2, §4.1 "Wordlist Corpora" (stopwords). <https://www.nltk.org/book/ch02.html>
- Norvig, P. *How to Write a Spelling Corrector*. <https://norvig.com/spell-correct.html>
- `emoji` Python package. <https://github.com/carpedm20/emoji>
- Unicode Consortium. *Full Emoji List*. <https://unicode.org/emoji/charts/full-emoji-list.html>
