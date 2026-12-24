---
course: NLP
course_title: "Natural Language Processing"
title: "Week 2 — Regular Expressions"
language: tr
source: NLP/02_week2_regular_expressions.md
covers:
  - "Regex'in yapı taşları: disjunction `[]` ve `|`, range, negation `[^...]`, alias'lar (`\\w`, `\\d`, `\\s`), wildcard ve quantifier'lar (`.`, `?`, `*`, `+`, `{}`), anchor'lar (`^`, `$`)."
  - "Sınıfta yazılan regex'ler: e-posta, `=)` / `=(`, yaş."
  - "Regex yazmak iteratif bir süreçtir: false positive / false negative kavramı."
  - "Precision ve Recall formülleri."
  - "Python `re` modülüyle pratik kullanım."
sections:
  - {line: 40, title: "Regular Expressions"}
  - {line: 46, title: "Disjunctions"}
  - {line: 61, title: "Ranges"}
  - {line: 70, title: "Negation"}
  - {line: 81, title: "Aliases for common patterns"}
  - {line: 94, title: "Wildcards, quantifiers and anchors"}
  - {line: 133, title: "Iterative process"}
  - {line: 143, title: "False Positive – False Negative"}
  - {line: 156, title: "Precision – Recall"}
  - {line: 177, title: "Regex use"}
  - {line: 191, title: "Python `re` modülü"}
  - {line: 261, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 272, title: "Endüstride"}
  - {line: 279, title: "Kaynaklar"}
---

## Week 2 — Regular Expressions

**Bu bölümde:**

- Regex'in yapı taşları: disjunction `[]` ve `|`, range, negation `[^...]`, alias'lar (`\w`, `\d`, `\s`), wildcard ve quantifier'lar (`.`, `?`, `*`, `+`, `{}`), anchor'lar (`^`, `$`).
- Sınıfta yazılan regex'ler: e-posta, `=)` / `=(`, yaş.
- Regex yazmak iteratif bir süreçtir: false positive / false negative kavramı.
- Precision ve Recall formülleri.
- Python `re` modülüyle pratik kullanım.

### Regular Expressions

- **Regular expressions (regex)** are a combination of characters used to match patterns in text. They are used to find specific text and patterns within textual data.
- Suppose we want to find all occurrences of words like: `Cat`, `Cats`, `cat`, `cats`, `kedi`, `kediler`. Using regular expressions, we can create a pattern that matches all of these variations in one search.
- Denemek için: <https://regex101.com/> (slaytta önerilen araç).

### Disjunctions

- `[]`: Anything inside the brackets will match — any **single** character within the set.
- `|`: The pipe symbol represents "or" between patterns.

| Pattern | Match |
|---------|-------|
| `[abc]` | `a`, `b`, or `c` |
| `[Cc]at` | `Cat` or `cat` |
| `[1234567890]` | any single digit from 0 to 9 |
| `[abc]d[1234]5` | combinations like `ad15`, `cd35`, ... (3 × 4 = 12 versions) |
| `[Cc]at|[Kk]edi` | `Cat`, `cat`, `Kedi`, or `kedi` |

- Dikkat: `|` etrafına boşluk koyma. `[Cc]at | [Kk]edi` yazarsan boşluklar da pattern'in parçası olur ("cat " veya " kedi" arar).

### Ranges

| Pattern | Match |
|---------|-------|
| `[A-Z]` | any uppercase letter |
| `[a-z]` | any lowercase letter |
| `[0-9]` | any single digit |
| `[A-Za-z0-9]` | any letter or digit (upper and lowercase included) |

### Negation

The caret symbol `^` at the **beginning** of a character class negates the pattern, meaning it will match anything except the characters inside the brackets.

| Pattern | Match |
|---------|-------|
| `[^A-Z]` | not an upper case letter |
| `[^Ss]` | not an `S` or `s` |
| `[^?]` | not a question mark |
| `[A^]` | `A` or `^` (caret başta değilse sıradan karakterdir) |

### Aliases for common patterns

Common shorthand notations in regular expressions simplify pattern matching.

| Pattern | Expansion | Match | Example |
|---------|-----------|-------|---------|
| `\w` | `[0-9a-zA-Z_]` | any alphanumeric character (letters, numbers, underscore) | **A**dverb |
| `\W` | `[^\w]` | any non-word character | Hi**!** |
| `\d` | `[0-9]` | any digit | **0**07 Bond |
| `\D` | `[^0-9]` | any non-digit | **C**risp |
| `\s` | `[ \r\t\n\f]` | any whitespace character (space, tab, newline) | Good**␠**news |
| `\S` | `[^\s]` | any non-whitespace character | **G**ood news |

### Wildcards, quantifiers and anchors

Wildcards are special characters used in regular expressions to represent specific matching behaviors.

- `.` – matches any character (except newline).
- `?` – makes the preceding character optional (matches 0 or 1 times).
- `*` – matches 0 or many times for the previous character.
- `+` – matches 1 or many times for the previous character.
- `{}` – limits the number of occurrences of the previous character (`{5}` tam 5, `{1,2}` 1 veya 2, `{2,}` en az 2).
- `^` – indicates the start (when not inside brackets). Slaytta "start of the word" deniyor; kesin tanım: **start of the string** (multiline modda satır başı).
- `$` – indicates the end of the string (multiline modda satır sonu).

| Pattern | Match |
|---------|-------|
| `Ch.r` | `Char`, `Cher`, `Ch r`, `Ch4r` |
| `Cats?` | `Cat` or `Cats` |
| `Vay*` | `Va`, `Vay`, `Vayyyy`, `Vayyyyyy` |
| `Me+rhaba` | `Merhaba`, `Meeeeerhaba` |
| `Vay{5}` | `Vayyyyy` |
| `^[\w].*[\W]$` | `All good!` (word karakteriyle başlayıp non-word karakterle biten her string) |
| `[\w]+` | bir veya daha fazla word karakteri (bir "kelime") |
| `[\d]*x?` | sıfır veya daha fazla rakam, ardından opsiyonel `x` (boş string'i de eşler) |

#### Sınıf içi alıştırmalar

- **`afs4596!cc.xx`** string'ini eşleyen bir regex: `^[a-zA-Z0-9!]+\.[a-z]{2}$`
- **Email:** `^[\w\-\.]+@[\w\-]+\.[\w\-]{2,4}$`
    - `[\w\-\.]+` → kullanıcı adı; `@`; `[\w\-]+` → domain; `\.`; `[\w\-]{2,4}` → uzantı.
    - Bu hâliyle `ad@sabanciuniv.edu` eşleşir ama `ad@sabanciuniv.edu.tr` eşleşmez (tek nokta bekliyor). Alt domain'leri de kapsamak için: `^[\w\-\.]+@([\w\-]+\.)+[\w\-]{2,4}$`.
- **`=)` and `=(` only:** `^(=\(|=\))+$` (bir veya daha fazla smiley'den oluşan string). Tek bir smiley için daha kısa hâli: `^=[()]$`.
- **Ages in a text:**
    - `\d{1,2}`: This will match any 1 or 2 digit numbers, typically used to match age.
        - `\d` → matches any digit.
        - `{1,2}` → matches 1 or 2 digits, ensuring we capture ages like 5, 23, etc.
    - `[123456789][\d]?`: This will match a number between 1 and 99.
        - `[123456789]` → matches the first digit, ensuring it is not zero.
        - `[\d]?` → optionally matches the second digit if it exists, allowing for one or two-digit numbers.
        - Kısa yazımı: `[1-9]\d?`.

### Iterative process

- **Key idea:** It's okay to go through several attempts before getting the perfect regular expression. Testing the regex against the dataset to ensure it matches as expected is part of the process.
- For example:
    - `the` may miss capitalized versions like "The".
    - `[Tt]he` can match both "The" and "the", but also undesired words like "o**the**r" or "**The**ology".
    - A refined approach like `\W[Tt]he\W` ensures we match the standalone word "the" while avoiding undesired matches.
    - Küçük bir eksik kalır: `\W[Tt]he\W` string'in en başındaki ya da en sonundaki "The"yi kaçırır (öncesinde/sonrasında karakter yok) ve eşleşmeye çevredeki karakterleri de dahil eder. Pratikte word boundary kullanılır: `\b[Tt]he\b`.
- Writing a regex is often iterative, requiring trial and error to refine it to suit the intended pattern while avoiding false positives or negatives.

### False Positive – False Negative

- **False Positive (FP):** Occurs when the regex matches something it shouldn't. For instance:
    - `[Tt]he` matches words like "other" and "Theology", which aren't standalone instances of "the".
- **False Negative (FN):** Happens when the regex misses something it should have matched. For instance:
    - `the` (lowercase) fails to match "The" (capitalized), which results in a missed match.
- These concepts are crucial in performance evaluation. An ideal regex will minimize both false positives and false negatives.

| | Gerçekte pozitif (eşleşmeliydi) | Gerçekte negatif (eşleşmemeliydi) |
|---|---|---|
| **Sistem "eşleşti" dedi** | True Positive (TP) | False Positive (FP) |
| **Sistem "eşleşmedi" dedi** | False Negative (FN) | True Negative (TN) |

### Precision – Recall

We want to reduce both FP and FN while increasing True Positives (TP) and True Negatives (TN) for good performance.

- **Precision:** Measures how many of the identified positives were actually correct. A higher precision means fewer false positives.

$$
\text{Precision} = \frac{TP}{TP + FP}
$$

- **Recall:** Measures how many actual positives were correctly identified. A higher recall means fewer false negatives.

$$
\text{Recall} = \frac{TP}{TP + FN}
$$

- $TP$: doğru eşleşenler, $FP$: eşleşmemesi gerekirken eşleşenler, $FN$: eşleşmesi gerekirken kaçırılanlar.
- Precision and recall help balance the trade-off between avoiding false positives and false negatives. High precision reduces false positives, while high recall ensures fewer missed matches.
- Regex örneğiyle: `the` → precision yüksek (bulduğu her şey gerçekten "the"), recall düşük ("The"leri kaçırır). `[Tt]he` → recall yüksek, precision düşük ("other", "Theology" de gelir).
- Bunu şöyle düşün: precision "yakaladıklarımın kaçı doğru?", recall "doğruların kaçını yakaladım?".

### Regex use

- **Main idea:** Regular expressions are powerful tools used in various text-related tasks, such as:
    - **Text validation:** Ensuring the format of the input (like emails or phone numbers) is correct.
    - **Text processing:** Parsing, searching, and extracting specific patterns in text data.
    - **Finding patterns:** Identifying repeated or complex sequences such as phrases, numbers, or other forms of text.
- Example: research involving Twitter data, where regex was used to identify phrases, locate two-digit numbers, and extract specific data patterns (hocanın kendi araştırmasından örnek).

![GPT-2 pre-tokenizer regex'i: contraction'lar, harf dizileri, sayılar, noktalama ve whitespace için alternatifler](../../../NLP/fig/nlpA_book_slp3_fig2_15.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 2.15 — [Chapter 2 "Words and Tokens" PDF](https://web.stanford.edu/~jurafsky/slp3/2.pdf)

Gerçek hayatta regex'in en çok çalıştığı yerlerden biri: GPT-2'nin tokenizer'ı BPE'den önce metni bu tek regex ile parçalara ayırıyor. Disjunction (`|`), `\p{L}` / `\p{N}` gibi Unicode sınıfları, negation (`[^...]`) ve lookahead (`(?!\S)`) aynı pattern'de; çıktıda `"We're"` → `'We'`, `"'re"` oluyor.

### Python `re` modülü

`re.findall` — pattern'in string içindeki tüm eşleşmelerini liste olarak döner:

```python
>>> re.findall(r'\bf[a-z]*', 'which foot or hand fell fastest')
['foot', 'fell', 'fastest']
>>> re.findall(r'(\w+)=(\d+)', 'set width=20 and height=10')
[('width', '20'), ('height', '10')]
```

> Kaynak: [re — Regular expression operations, `re.findall`](https://docs.python.org/3/library/re.html#re.findall) — Python 3.15.3 documentation

`re.split` — pattern'e göre böler (en basit tokenizer):

```python
>>> re.split(r'\W+', 'Words, words, words.')
['Words', 'words', 'words', '']
>>> re.split(r'(\W+)', 'Words, words, words.')
['Words', ', ', 'words', ', ', 'words', '.', '']
>>> re.split(r'\W+', 'Words, words, words.', maxsplit=1)
['Words', 'words, words.']
>>> re.split('[a-f]+', '0a3B9', flags=re.IGNORECASE)
['0', '3', '9']
```

> Kaynak: [re — Regular expression operations, `re.split`](https://docs.python.org/3/library/re.html#re.split) — Python 3.15.3 documentation

"Finding all adverbs" — `\b` word boundary ile kelime sonu yakalama:

```python
>>> text = "He was carefully disguised but captured quickly by police."
>>> re.findall(r"\w+ly\b", text)
['carefully', 'quickly']
```

> Kaynak: [re — Regular expression examples, Finding all Adverbs](https://docs.python.org/3/library/re.html#finding-all-adverbs) — Python 3.15.3 documentation

`re.sub` — eşleşen kısmı değiştirme; `\1` ilk capture group'a referans:

```python
>>> re.sub(r'def\s+([a-zA-Z_][a-zA-Z_0-9]*)\s*\(\s*\):',
...        r'static PyObject*\npy_\1(void)\n{',
...        'def myfunc():')
'static PyObject*\npy_myfunc(void)\n{'
```

> Kaynak: [re — Regular expression operations, `re.sub`](https://docs.python.org/3/library/re.html#re.sub) — Python 3.15.3 documentation

Dersteki "the" örneğini ve precision/recall hesabını birleştiren küçük bir deney:

```python
import re

text = "The other day the theology student said: the end. The"
gold = 4  # standalone the/The sayısı: The, the, the, The

for pattern in [r"the", r"[Tt]he", r"\W[Tt]he\W", r"\b[Tt]he\b"]:
    found = re.findall(pattern, text)
    # sadece tam kelime olanlar doğru kabul edilir
    tp = len(re.findall(r"\b[Tt]he\b", " ".join(m.strip(" .:") for m in found
                                                 if m.strip(" .:") in ("the", "The"))))
    fp = len(found) - tp
    fn = gold - tp
    print(f"{pattern:14} TP={tp} FP={fp} FN={fn} "
          f"P={tp / (tp + fp):.2f} R={tp / (tp + fn):.2f}")
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### Sık yapılan hatalar / sınav tuzakları

- `^` iki ayrı anlama gelir: `[^abc]` içinde **negation**, köşeli parantez dışında **start anchor**. `[A^]` ise sadece "A veya ^".
- `[abc]` **tek** karakter eşler; `abc` üç karakterlik dizi eşler. `[Cc]at|[Kk]edi` içindeki `|` tüm sol ve sağ tarafı ayırır (precedence en düşük operatör).
- `*` sıfır tekrarı da kabul eder: `Vay*` → "Va" eşleşir. En az bir tane istiyorsan `+`.
- `.` gerçek nokta değildir; gerçek nokta için `\.` yaz (e-posta regex'indeki gibi).
- Quantifier'lar varsayılan olarak **greedy**'dir: `<.*>` bir satırdaki ilk `<` ile son `>` arasını komple yutar; HTML tag'i için `<.*?>` (lazy) kullan.
- Python 3'te `\w` Unicode harfleri de eşler ("ş", "ğ" dahil); slayttaki `[0-9a-zA-Z_]` açılımı yalnızca ASCII modunda (`re.ASCII`) birebir geçerlidir.
- Python'da pattern'leri raw string olarak yaz: `r"\bthe\b"`. Aksi hâlde `"\b"` backspace karakteri olur.
- Precision'ın paydası sistemin "pozitif" dedikleri ($TP+FP$), recall'ın paydası gerçekte pozitif olanlar ($TP+FN$). İkisini karıştırma.

### Endüstride

- Regex; log parsing, input validation (e-posta, telefon, IBAN), veri temizleme (URL/HTML/mention silme) ve hızlı "baseline" bilgi çıkarımı için hâlâ ilk başvurulan araçtır.
- Python'da standart `re`; daha gelişmiş Unicode desteği ve possessive quantifier için üçüncü parti `regex` paketi; çok büyük veride Hyperscan / RE2 gibi backtracking yapmayan motorlar (ReDoS riskine karşı).
- SQL tarafında da aynı sözdizimi karşına çıkar: PostgreSQL `~`, `regexp_replace`, `regexp_matches`.
- Kural: regex'i yazdıktan sonra mutlaka gerçek veriden örneklerle FP/FN say; "çalışıyor gibi" görünmesi yetmez.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft, August 19, 2026). Chapter 2 "Words and Tokens" (dersin kullandığı eski taslakta: Chapter 2 "Regular Expressions, Text Normalization, Edit Distance"). <https://web.stanford.edu/~jurafsky/slp3/>
- Python Software Foundation. *re — Regular expression operations*. <https://docs.python.org/3/library/re.html>
- Kuchling, A. M. *Regular Expression HOWTO*. <https://docs.python.org/3/howto/regex.html>
- regex101: online regex tester. <https://regex101.com/>
