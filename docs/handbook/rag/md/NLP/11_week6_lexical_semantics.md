---
course: NLP
course_title: "Natural Language Processing"
title: "Week 6 — Semantics and Embeddings: Lexical Semantics"
language: tr
source: NLP/11_week6_lexical_semantics.md
covers:
  - "Neden word meaning? N-gram ve classification'da kelimeler sadece karakter dizileriydi; Q&A örnekleriyle lexical semantics ihtiyacı."
  - "Lemma ve sense, polysemy; synonymy (ve neden \"perfect synonymy\" yok), similarity (SimLex-999), word association."
  - "Semantic fields, antonymy türleri, connotation ve üç affective dimension (valence, arousal, dominance)."
  - "Ontology (WordNet) ile inference; kaç sense olmalı; Word Sense Disambiguation (WSD)."
  - "Devamı (vector semantics, TF-IDF, Word2Vec) bir sonraki parçada: \"Week 6 (devam) — Computational Semantics\"."
sections:
  - {line: 49, title: "Learning goals (Week 6)"}
  - {line: 58, title: "Semantics and Embeddings"}
  - {line: 67, title: "Word Meanings"}
  - {line: 102, title: "Lemmas and Senses"}
  - {line: 121, title: "Example 3 — Synonyms and paraphrasing"}
  - {line: 127, title: "Relation between senses: Synonymy"}
  - {line: 149, title: "Example 4 — Related words"}
  - {line: 156, title: "Relation between senses: Similarity"}
  - {line: 178, title: "Relation: Word association (relatedness)"}
  - {line: 190, title: "Semantic Fields"}
  - {line: 202, title: "Relation between senses: Antonymy"}
  - {line: 218, title: "Connotations (Sentiment)"}
  - {line: 253, title: "Example 5 — Inference"}
  - {line: 261, title: "Ontologies"}
  - {line: 328, title: "How many senses?"}
  - {line: 339, title: "Word Sense Disambiguation (WSD)"}
  - {line: 371, title: "Bridge to computational semantics"}
  - {line: 375, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 385, title: "Endüstride"}
  - {line: 392, title: "Pratik"}
  - {line: 402, title: "Kaynaklar"}
---

## Week 6 — Semantics and Embeddings: Lexical Semantics

**Bu bölümde:**

- Neden word meaning? N-gram ve classification'da kelimeler sadece karakter dizileriydi; Q&A örnekleriyle lexical semantics ihtiyacı.
- Lemma ve sense, polysemy; synonymy (ve neden "perfect synonymy" yok), similarity (SimLex-999), word association.
- Semantic fields, antonymy türleri, connotation ve üç affective dimension (valence, arousal, dominance).
- Ontology (WordNet) ile inference; kaç sense olmalı; Word Sense Disambiguation (WSD).
- Devamı (vector semantics, TF-IDF, Word2Vec) bir sonraki parçada: "Week 6 (devam) — Computational Semantics".

> Ana kaynak: SLP3 Chapter 6 "Vector Semantics and Embeddings" (6.1 Lexical Semantics) ve WordNet / WSD eki. Week 6 slaytları "Semantics and Embeddings".

### Learning goals (Week 6)

1. Describe computational word meanings.
2. Calculate similarity between word vectors.
3. Apply tf-idf to words given a dataset.
4. Understand word embeddings such as Word2Vec.

(2–4 numaralı hedefler vector semantics bölümünde.)

### Semantics and Embeddings

- **Semantics** (anlam bilimi): anlamın dilde nasıl temsil edildiği ve anlaşıldığı.
    - NLP'de semantics, bilgisayarların kelimelerin, ifadelerin ve cümlelerin arkasındaki anlamı yorumlamasına yardım eder.
    - Kelime anlamını anlamak, arama motorları veya chatbot'lar gibi sistemlerin doğru cevap vermesini sağlar.
    - Kelimelerin birden fazla anlamı olabilir → **belirsizlikleri çözmek** (resolving ambiguities) kritik.
- **Embeddings:** kelimelerin vektör uzayındaki matematiksel temsilleri; bilgisayarların kelimeler arası ilişkileri anlamasını sağlar (ör. *king* ve *queen* anlamca yakın).
- **Lexical semantics:** kelimelerin anlamına ve aralarındaki ilişkilere (synonyms, antonyms, homonyms…) odaklanır. Kelimeler bağlama göre farklı anlamlara gelebildiği için önemli.

### Word Meanings

- Belirli bir kelime ne anlama gelir?
- Önceki haftalarda gördüğümüz **N-gram** ve **text classification** yöntemlerinde:
    - kelimeler sadece **karakter dizileri** (strings),
    - anlamlar dikkate alınmıyor ("seagull" ile "puffin" arasında hiçbir bağ yok).
- NLP sistemlerinde anlamı nasıl temsil edebiliriz?
- Kelime anlamı teorisi bize yardım edebilir mi? → istenen özellikler (desiderata), **lexical semantics**.
- Lexical semantics NLP için, özellikle **natural language understanding** için neden önemli? → aşağıdaki Q&A örnekleri.

#### Example 1 — Question conversion

Bir Q&A sistemimiz olsun.

- **Question:** *When was the Republic of Türkiye founded?*
- **Text available to the machine:** *The Republic of Türkiye was founded on October 29, 1923.*
- **Çözüm:** Soruyu bir ifadeye çevir ve ara (ör. Google'da):
    - "The Republic of Türkiye was founded on \*"
    - "The Republic of Korea was founded on \*"
    - "X was founded on \*"
- Soruları ifadelere çevirmek için **syntactic rules** (cümle yapısı, İngilizce gramer kuralları) modellemek kolay. Bu örnekte anlam bilgisine gerek yok.

#### Example 2 — Word senses

- **Question:** *What plants are native to Scotland?*
- **Text available:** *A new chemical plant was opened in Scotland.*
- **Answer:** Chemical plant? → Yanlış!
- "plant" iki farklı anlama gelebilir:
    - **Botanical plant** (bitki): doğal flora,
    - **Chemical/industrial plant** (fabrika): endüstriyel tesis.
- Sistem soruyu işlerken "plant"ı endüstriyel anlamla eşleştirirse alakasız/yanlış cevap verir. **Words can have different meanings (senses).**
- Çözüm: **contextual clues** ve lexical semantics:
    - *"What plants are native to Scotland?"* → *native* ve *Scotland* botanik anlamı işaret eder.
    - *"A new chemical plant was opened in Scotland."* → *chemical* ve *opened* endüstriyel anlamı işaret eder.

### Lemmas and Senses

| Kavram | Tanım | Örnek |
|---|---|---|
| **Lemma** | Kelimenin temel / sözlük hâli (citation form) | *mouse* (N) |
| **Sense** (anlam, "concept") | Kelimenin anlam bileşeni; bağlamdaki spesifik anlam | 1. any of numerous small rodents… <br> 2. a hand-operated device that controls a cursor… |

(Örnek, online thesaurus **WordNet**'ten uyarlanmıştır.)

- **Polysemy** (çok anlamlılık): bir lemma'nın birden fazla sense'i olabilir — lemmas can be **polysemous**.
    - *Mouse* → kemirgen ya da bilgisayar cihazı.
    - *Plant* → canlı organizma (bitki) ya da endüstriyel tesis (fabrika).

![WordNet 3.0'da "bass" isminin 8 sense'i: müzikteki en pes ses, bas şarkıcı, levrek türleri, bas enstrüman...](../../../NLP/fig/nlpA_book_slp3_figI_1.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure I.1 — [Appendix I "Word Senses and WordNet" PDF](https://web.stanford.edu/~jurafsky/slp3/I.pdf)

Polysemy'nin uç bir örneği: tek bir lemma (*bass*) için 8 sense. Üst simgeler (bass¹, bass⁴, ...) aynı yazılışın farklı sense'lerini ayırıyor; bazı sense'ler müzik, bazıları balık alanına ait — yani bunlar aslında homonym.

### Example 3 — Synonyms and paraphrasing

- **Question:** *Where did Donald Trump go on vacation?*
- **Text available:** *Donald Trump spent his holiday in Bali.*
- **Zorluk:** Sistem *vacation* ve *holiday*'in **synonym** (eş anlamlı) olduğunu tanımalı; soru ve metin farklı kelimeler kullansa da aynı anlamı taşıyor. **Different words can have the same meaning.**

### Relation between senses: Synonymy

- **Synonyms** have the same meaning in **some or all contexts**:
    - couch / sofa
    - automobile / car
    - water / H₂O
- **There is no perfect synonymy (probably).** Bir bağlamda aynı anlamı verirken başka bağlamlarda farklılaşabilirler. Synonym'ler şu açılardan farklılaşabilir:
    1. **Politeness:** *pass away* (daha kibar) vs. *die*.
    2. **Slang:** argo vs. standart kullanım.
    3. **Genre / style:** *commence* (formal) vs. *start* (informal).
- (Linguistic **principle of contrast**: biçimdeki her fark anlamda da bir farka işaret eder — SLP3 6.1.)

#### Context shapes word usage

- Bir kelimenin anlamı ve uygunluğu çoğu zaman domain'e/ortama bağlıdır:
    - *water* günlük konuşmada; *H₂O* bilimsel/kimyasal bağlamlarda.
    - Slayttaki örnek: **surfing** bağlamında *H₂O* (sörfçü jargonunda) kullanılabilir — yine bağlama özgü bir tercih.
- **Synonym'lerin ince farkları:** her durumda birbirinin yerine geçmezler.
    - *big house* = *large house* ✔
    - *my big sister* (ablam, doğal) ≠ *my large sister* (doğal değil; "iri yapılı kız kardeşim" gibi anlaşılır) ✘
    - Yani *big* ve *large*, "büyük boyutlu" anlamında synonym, ama *big*'in "yaşça büyük" sense'i *large*'da yok.

### Example 4 — Related words

- **Question:** *How many tires does a bicycle have?*
- **Text available:** *Motorcycles have two tires.*
- **Zorluk:** Metin bisikletten bahsetmiyor; sistem motosiklet ile bisikletin **benzer** olduğunu çıkarmalı. Kelimeler başka şekillerde de ilişkili olabilir ve bu ilişkileri yakalamamız gerekir.
- **Knowledge transfer:** ilişkileri anlayarak (ikisi de iki tekerlekli taşıt) bilgi bir domain'den diğerine genellenebilir. (Dikkat: bu çıkarım bu örnekte işe yarıyor ama genelde riskli — benzerlik özdeşlik değildir.)

### Relation between senses: Similarity

- **Similar words:** synonym değil, ama anlamın **bir öğesini paylaşan** kelimeler.
    - car / bicycle
    - cow / horse (ikisi de dört ayaklı çiftlik hayvanı)
- Kelimeler veya kavramlar benzer özellikler paylaştığı için ilişkili olabilir: *motorcycle* ve *bicycle* ikisi de iki tekerlekli ve ulaşım aracı.

#### Ask humans — SimLex-999

Benzerliği ölçmenin bir yolu insanlara sormak. **SimLex-999** veri seti (Hill et al., 2015) kelime çiftleri için insanların verdiği 0–10 benzerlik puanlarını içerir:

| word1 | word2 | similarity |
|---|---|---|
| vanish | disappear | 9.8 |
| behave | obey | 7.3 |
| belief | impression | 5.95 |
| muscle | bone | 3.65 |
| modest | flexible | 0.98 |
| hole | agreement | 0.3 |

Bu tür veri setleri, embedding'lerin ürettiği benzerlik skorlarını (cosine similarity — sonraki bölüm) değerlendirmek için **gold standard** olarak kullanılır.

### Relation: Word association (relatedness)

Kelimeler başka şekillerde de ilişkili olabilir: **similar** değil ama **related** (associated).

| Similarity | Association |
|---|---|
| coffee ↔ tea (similar) | coffee ↔ cup (related, but not similar) |
| happy ↔ joyful (similar) | happy ↔ party (associated) |

- Coffee ile cup aynı türden şeyler değil, ama aynı olayda/sahnede birlikte geçiyorlar.
- Relatedness'in yaygın bir türü → **semantic field**.

### Semantic Fields

Bir **semantic field** (anlam alanı), belirli bir semantic domain'i kapsayan ve **birbirleriyle yapılandırılmış ilişkileri** olan kelimeler grubudur — rastgele değil, alan içinde mantıklı bağlantıları var.

| Domain | Words | Açıklama |
|---|---|---|
| **hospitals** (hastaneler) | surgeon, scalpel, nurse, anesthetic, hospital | Sağlık domain'i, hastane ortamının öğeleri |
| **restaurants** (restoranlar) | waiter, menu, plate, food, chef | Yemek ve restoran ortamı |
| **houses** (evler) | door, roof, kitchen, family, bed | Evin parçaları ve ev hayatıyla ilgili kavramlar |

(Semantic field'lar topic model'lerle — ör. LDA — de bağlantılı: bir topic, birlikte geçen kelimelerin kümesidir.)

### Relation between senses: Antonymy

- **Antonyms:** anlamın **sadece bir feature**'ına göre zıt olan sense'ler. **Diğer açılardan çok benzerler!**
    - *hot / cold*: ikisi de sıcaklığı tarif eder, sadece ölçeğin zıt uçlarındadır.
- Örnekler: dark/light, short/long, fast/slow, rise/fall, hot/cold, up/down, in/out.

Antonym türleri:

| Tür | Tanım | Örnekler |
|---|---|---|
| **Binary opposition** | Net, ikili zıtlık; arası yok | on ↔ off, up ↔ down, in ↔ out |
| **Opposite ends of a scale** (gradable) | Bir ölçeğin zıt uçları; ara değerler var | short ↔ long (orta uzunluk var), hot ↔ cold ("warm" arada), fast ↔ slow |
| **Reversives** | Birbirini tersine çeviren eylemler / yön değişimi | rise ↔ fall, up ↔ down, build ↔ destroy |

- Antonym'ler çok benzer bağlamlarda geçtiği için (aşağıda göreceğimiz) **distributional** yöntemler onları sık sık **benzer** bulur — embedding'lerin bilinen bir zaafı.

### Connotations (Sentiment)

- Kelimelerin **denotative** (sözlük/literal) anlamlarının yanında **connotative / affective** anlamları da var: duygusal çağrışımlar.
- Aynı şeyi tarif etmek için seçilen kelimeler farklı connotation'lar sinyal edebilir:
    - **Positive:** copy, replica, reproduction (meşru ya da nötr çoğaltma)
    - **Negative:** fake, knockoff, forgery (gayrimeşru, sahtekâr, düşük kalite)
- Week 3'teki sentiment lexicon'lar tam olarak bu connotation bilgisini kodluyor.

#### Three affective dimensions of words

Osgood et al. (1957): kelimeler 3 duygusal boyutta değişiyor gibi görünür:

- **Valence** (hoşluk): uyaranın **hoşluğu** (pleasantness). *love* → yüksek valence, *hate* → düşük.
- **Arousal** (uyarılma): uyaranın uyandırdığı duygunun **yoğunluğu**. *exciting* → yüksek, *calm* → düşük.
- **Dominance** (hakimiyet): uyaranın uyguladığı **kontrol** derecesi. *powerful* → yüksek, *weak* → düşük.

Değerler **NRC VAD Lexicon**'dan (Mohammad, 2018), 0–1 ölçeği:

| Dimension | Yüksek uç | Skor | Düşük uç | Skor |
|---|---|---|---|---|
| **Valence** | love | 1.000 | toxic | 0.008 |
| | happy | 1.000 | nightmare | 0.005 |
| **Arousal** | elated | 0.960 | mellow | 0.069 |
| | frenzy | 0.965 | napping | 0.046 |
| **Dominance** | powerful | 0.991 | weak | 0.045 |
| | leadership | 0.983 | empty | 0.081 |

- Osgood'un fikri önemli: bir kelimeyi **3 sayılık bir vektör** (3 boyutlu uzayda bir nokta) olarak temsil etmek → vector semantics'in erken bir öncüsü.

![NRC VAD Lexicon'dan örnek kelimelerin valence, arousal ve dominance değerleri](../../../NLP/fig/nlpA_book_slp3_fig23_4.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 23.4 — [Chapter 23 "Lexicons for Sentiment, Affect, and Connotation" PDF](https://web.stanford.edu/~jurafsky/slp3/23.pdf) (değerler Mohammad, 2018, [ACL Anthology P18-1017](https://aclanthology.org/P18-1017/))

Kitaptaki örnekler yukarıdaki tabloyu tamamlıyor: *vacation* (.840) ile *torture* (.115) valence'ta, *enraged* (.962) ile *napping* (.046) arousal'da, *powerful* (.991) ile *weak* (.045) dominance'ta iki uçta. Her kelime bu üç sayıyla 3 boyutlu uzayda bir nokta oluyor.

### Example 5 — Inference

- **Question:** *Is December a winter month in the UK?*
- **Text available to the machine:**
    - *December is a winter month in the Northern Hemisphere.*
    - *The UK is in the Northern Hemisphere.*
- **Zorluk:** Mevcut bilgiden **inference** (çıkarım) gerekiyor: UK Kuzey Yarımküre'de ve Aralık Kuzey Yarımküre'de kış ayı → Aralık UK'de de kış ayı.

### Ontologies

- **Ontology:** nesneleri (objects) ve nesneler arasındaki ilişkileri (relations) tanımlayan **formal bir bilgi temsili**.
- WordNet gibi iyi bir ontology bu tür problemleri çözmeye yardım edebilir.

**"Is December a winter month in the UK?" için ontology:**

- **Objects:**
    - Country: Türkiye, UK, USA, Japan, …
    - Hemisphere (yarımküre): Northern, Southern, Eastern, Western
    - Season (mevsim): Fall, Winter, Spring, Summer
    - Month (ay): January, February, …, December
- **Properties:**
    - `is_in`: Country → Hemisphere
    - `is_a_winter_month`: Month → Season (yarımküreye göre)
    - `is_a_summer_month`: Month → Season (yarımküreye göre)
- **Relations:**
    - UK – `is_in` – Northern Hemisphere
    - December – `is_a_winter_month` – Northern Hemisphere
    - December – `is_a_summer_month` – Southern Hemisphere
    - **Kural:** X – `is_a_winter_month` – Northern Hemisphere → X – `is_a_summer_month` – Southern Hemisphere

İlk iki ilişkiyi zincirleyerek cevap çıkar: **Evet.**

- **Ontology kurmak çok maliyetli** (elle, uzmanlarca).
- **Sınırlı türde sorulara** cevap vermen gerekiyorsa etkili.
- **WordNet:** iyi bilinen bir ontology (lexical database); NLTK üzerinden erişilebilir. Synset'ler (aynı sense'i paylaşan lemma kümeleri), tanımlar, örnek cümleler ve **hypernym** (üst kavram, *dog → canine*) / **hyponym** gibi ilişkiler içerir.

![WordNet'te bass³ (bas şarkıcı) ve bass⁷ (bas enstrüman) sense'lerinin hypernym zincirleri; ikisi de en tepede "entity"de birleşiyor](../../../NLP/fig/nlpA_book_slp3_figI_5.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure I.5 — [Appendix I "Word Senses and WordNet" PDF](https://web.stanford.edu/~jurafsky/slp3/I.pdf)

Hypernym ilişkisi her sense için ayrı bir zincir kuruyor: bas şarkıcı → singer → musician → performer → person → ... → entity; bas enstrüman → musical instrument → device → artifact → ... → entity. Aynı lemma'nın iki sense'i ontology'de tamamen farklı dallarda.

![WordNet bir graph olarak: synset'ler node, is-a / has-part / antonym / attribute / nominalizes ilişkileri edge](../../../NLP/fig/nlpA_book_slp3_figI_6.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure I.6 — [Appendix I "Word Senses and WordNet" PDF](https://web.stanford.edu/~jurafsky/slp3/I.pdf) (figür Navigli, 2016'dan)

Ontology'nin "objects + relations" tanımının WordNet'teki karşılığı: {car, auto, automobile, ...} synset'i is-a ile {motor vehicle}'a, has-part ile {car window}, {air bag}'e bağlı; {fast} ve {slow} antonym. Yukarıdaki December/UK ontology'si de aynı yapıda, sadece elle kurulmuş.

#### NLTK ile WordNet

```python
>>> from nltk.corpus import wordnet as wn
>>> wn.synsets('dog')
[Synset('dog.n.01'), Synset('frump.n.01'), Synset('dog.n.03'), Synset('cad.n.01'),
Synset('frank.n.02'), Synset('pawl.n.01'), Synset('andiron.n.01'), Synset('chase.v.01')]
>>> print(wn.synset('dog.n.01').examples()[0])
the dog barked all night
>>> wn.synset('dog.n.01').lemmas()
[Lemma('dog.n.01.dog'), Lemma('dog.n.01.domestic_dog'), Lemma('dog.n.01.Canis_familiaris')]
>>> dog = wn.synset('dog.n.01')
>>> cat = wn.synset('cat.n.01')
>>> sorted(dog.hypernyms())
[Synset('canine.n.02'), Synset('domestic_animal.n.01')]
>>> dog.path_similarity(cat)
0.2...
>>> dog.wup_similarity(cat)
0.857...
```

> Kaynak: [NLTK :: Sample usage for wordnet](https://www.nltk.org/howto/wordnet.html) — NLTK WordNet howto (doctest satırları birleştirilmiştir)

- `wn.synsets('dog')`: "dog" lemma'sının tüm sense'leri (polysemy; fiil sense'i `chase.v.01` dahil).
- `lemmas()`: aynı synset'teki synonym'ler (dog, domestic_dog, Canis_familiaris).
- `path_similarity` / `wup_similarity`: hypernym hiyerarşisindeki yol uzunluğuna dayalı **ontology tabanlı similarity** — embedding tabanlı similarity'nin alternatifi.

### How many senses?

- **Zorluk:** Bir kelime için kaç sense yakalamak istediğimize nasıl karar veririz?
- **General meaning vs. fine-grained meaning:**
    - *He showed a lot of interest in the painting.* → genel anlam (merak/ilgi)
    - *Swimming is one of my interests.* → daha ince anlam (hobi)
- **Key issues:**
    - Data gerekir ve **çok fazla fine-grained sense** tanımı sistemleri zorlaştırır (performansı ve netliği düşürür).
    - **Dil farklılıkları:** WordNet'te *interest* için **7 sense** var (noun); Almancaya çevrildiğinde **3 sense**'e iniyor → sense ayrımı dile özgü.
- **Çözüm:** pratik uygulama için en kullanışlı sense sayısını **veriye** bakarak belirle; sense tanımlarını gereksiz karmaşıklaştırma.

### Word Sense Disambiguation (WSD)

- **WSD** (kelime anlam ayrımı): bir kelimenin **bağlamına** bakarak doğru sense'ini belirleme.
- **Nasıl?**
    - **Early methods:** rule-based (kural tabanlı) sistemler — önceden tanımlı kurallar, esneklik yok.
    - **Data-driven methods** iyi çalışıyor: veriyle model eğit.
- **Geçen haftaki classification görevlerine benzer:** kelimeler ve (bağlamdaki) sense etiketleriyle bir classifier eğitebiliriz:
    - *He showed a lot of interest/INTEREST_CURIOSITY in the painting.*
    - *Swimming is one of my interests/INTEREST_HOBBY.*
    - **Input:** context words (+ hedef kelime). **Output:** hedef kelimenin predicted sense'i.

![All-words WSD: cümledeki her içerik kelimesi (x) için WordNet sense'leri arasından doğru olanı (y) seçme](../../../NLP/fig/nlpA_book_slp3_figI_8.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure I.8 — [Appendix I "Word Senses and WordNet" PDF](https://web.stanford.edu/~jurafsky/slp3/I.pdf)

Figür görevi tek kelimeden tüm cümleye genişletiyor: *an electric guitar and bass player stand off to one side* cümlesinde her içerik kelimesinin aday sense'leri sarı kutularda, doğru olanlar mavi (ör. *bass* için bass⁷ = enstrüman; "low range" (bass¹) ya da balık (bass⁴) değil). Her kelime için ayrı bir sense inventory var; bu yüzden supervised WSD her kelime için ayrı etiketli veri istiyor.
- **Challenges — supervised olarak maliyetli:**
    - Her yeni kelime için bağlamlarla eşleşen **etiketli veri** gerekir (her kelime ayrı bir classification problemi).
    - **Unseen words / contexts:** eğitimde görülmemiş kelime ya da bağlamlarla zorlanır.
- Supervised olmayan klasik bir alternatif: **Lesk algoritması** — bağlamdaki kelimelerle her sense'in sözlük tanımı (gloss) arasındaki örtüşmeye bakar.

```python
>>> from nltk.wsd import lesk
>>> sent = ['I', 'went', 'to', 'the', 'bank', 'to', 'deposit', 'money', '.']
>>> print(lesk(sent, 'bank', 'n'))
Synset('savings_bank.n.02')
```

> Kaynak: [NLTK :: Sample usage for wsd](https://www.nltk.org/howto/wsd.html) — NLTK WSD howto (`nltk.wsd.lesk`)

- "deposit" ve "money" kelimeleri finansal sense'i seçtiriyor (nehir kıyısı değil). Basit Lesk'in doğruluğu düşüktür; günümüzde WSD için **contextual embedding** (BERT) tabanlı yöntemler kullanılıyor.

### Bridge to computational semantics

Bu bölümdeki problemlerin (synonymy, similarity, relatedness, sense'ler, unseen words) çoğunu tek bir çerçevede ele alan yaklaşım **vector semantics**: "similar contexts = similar meanings" (Wittgenstein, Harris). Devamı → **Week 6 (devam) — Computational Semantics: Vector Semantics, TF-IDF and Word2Vec**.

### Sık yapılan hatalar / sınav tuzakları

- **Lemma ≠ sense:** lemma kelimenin sözlük hâli (*mouse*); sense o lemma'nın anlamlarından biri. Bir lemma birden çok sense'e sahipse **polysemous**.
- **Similarity ≠ relatedness:** coffee–tea **similar**; coffee–cup **related/associated** ama similar değil.
- **Synonymy mükemmel değil:** *big sister* ≠ *large sister*; politeness, slang, genre farkları.
- **Antonym'ler aslında çok benzer:** sadece bir anlam feature'ında zıttır. Türleri: binary opposition, gradable (scale), reversives.
- **VAD:** valence = hoşluk, arousal = yoğunluk, dominance = kontrol. Karıştırma.
- Ontology'ler güçlü inference sağlar ama **pahalı** ve **dar kapsamlı**; WordNet NLTK'den erişilir.
- WSD supervised olarak bir **classification** problemidir; zayıf noktası etiketli veri maliyeti ve görülmemiş kelimeler.

### Endüstride

- **WordNet / Open Multilingual WordNet** (`nltk.corpus.wordnet`, `wn` paketi): synonym genişletme (query expansion), lemmatization (`WordNetLemmatizer`), basit similarity.
- **Kurumsal ontology / knowledge graph'lar:** Wikidata, schema.org, tıpta SNOMED CT ve UMLS; RAG sistemlerinde LLM'e yapılandırılmış bilgi sağlamak için.
- **Affective lexicon'lar:** NRC VAD ve NRC Emotion Lexicon, pazarlama ve sosyal medya analizinde feature olarak.
- **WSD bugün:** ayrı bir pipeline adımı olarak nadiren kullanılıyor; contextual embedding'ler (BERT, LLM'ler) sense ayrımını örtük olarak yapıyor. Word similarity benchmark'ları (SimLex-999, WordSim-353) embedding değerlendirmede hâlâ standart.

### Pratik

1. **(Week 6 Tophat)** Ne tür bir text classification sistemi isterdin? (Açık uçlu — örnek: şarkı sözü duygu eşleştirme sistemi.)
2. *coffee–tea*, *coffee–cup*, *hot–cold*, *couch–sofa* çiftlerini synonymy / similarity / association / antonymy olarak sınıflandır.
    - **Cevap:** couch–sofa synonymy; coffee–tea similarity; coffee–cup association; hot–cold antonymy (gradable).
3. *rise/fall*, *on/off*, *short/long* hangi antonym türü?
    - **Cevap:** reversive; binary opposition; gradable (opposite ends of a scale).
4. *"What plants are native to Scotland?"* sorusunda doğru sense'i hangi bağlam kelimeleri belirler?
    - **Cevap:** *native*, *Scotland* (ve soru kalıbı) → botanik sense; *chemical*, *opened* ise endüstriyel sense'i işaret ederdi.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 6 (6.1 Lexical Semantics) ve "Word Senses and WordNet" eki. <https://web.stanford.edu/~jurafsky/slp3/>
- Miller, G. A. (1995). WordNet: A Lexical Database for English. *Communications of the ACM* 38(11), 39–41. <https://doi.org/10.1145/219717.219748>
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft, August 2026), Appendix I "Word Senses and WordNet" (Figure I.1, I.5, I.6, I.8 buradan). <https://web.stanford.edu/~jurafsky/slp3/I.pdf>
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft, August 2026), Chapter 23 "Lexicons for Sentiment, Affect, and Connotation" (Figure 23.4). <https://web.stanford.edu/~jurafsky/slp3/23.pdf>
- Navigli, R. (2016). Chapter 20. Ontologies. In R. Mitkov (ed.), *The Oxford Handbook of Computational Linguistics* (2nd ed.). (Figure I.6'nın asıl kaynağı; SLP3 üzerinden kullanıldı.)
- Hill, F., Reichart, R. & Korhonen, A. (2015). SimLex-999: Evaluating Semantic Models with (Genuine) Similarity Estimation. *Computational Linguistics* 41(4). <https://aclanthology.org/J15-4004/>
- Osgood, C. E., Suci, G. J. & Tannenbaum, P. H. (1957). *The Measurement of Meaning*. University of Illinois Press.
- Mohammad, S. (2018). Obtaining Reliable Human Ratings of Valence, Arousal, and Dominance for 20,000 English Words. *ACL 2018*. <https://aclanthology.org/P18-1017/>
- Lesk, M. (1986). Automatic sense disambiguation using machine readable dictionaries. *SIGDOC '86*. <https://doi.org/10.1145/318723.318728>
- NLTK WordNet howto: <https://www.nltk.org/howto/wordnet.html>; NLTK WSD howto: <https://www.nltk.org/howto/wsd.html>
