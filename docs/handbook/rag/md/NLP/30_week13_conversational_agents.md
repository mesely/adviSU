---
course: NLP
course_title: "Natural Language Processing"
title: "Week 13 — Conversational Agents (Chatbots and Dialogue Systems)"
language: tr
source: NLP/30_week13_conversational_agents.md
covers:
  - "Conversational agent nedir; iki tür: **chatbot**'lar ve **goal-based (task-based) dialogue agent**'lar."
  - "İnsan konuşmasının özellikleri: turns, barge-in / end-pointing, speech (dialogue) acts, grounding, adjacency pairs, subdialogues, presequences, initiative, inference."
  - "Chatbot mimarileri: rule-based (ELIZA, PARRY) ve corpus-based (response by retrieval / by generation, hybrid: Chirpy Cardinal, XiaoIce, BlenderBot)."
  - "Task-based sistemler: frame ve slot'lar, GUS mimarisi, domain/intent/slot filling; **dialogue-state architecture** (NLU, dialogue state tracker, dialogue policy, NLG)."
  - "Değerlendirme (task success, slot error rate, insan değerlendirmesi) ve tasarım: user-centered design, Wizard of Oz, etik (safety, representational harm, privacy, Microsoft Tay)."
  - "Kod: NLTK ELIZA, regex slot filling, sentence-transformers ile retrieval tabanlı cevap, Hugging Face chat pipeline'ı, slot error rate."
sections:
  - {line: 46, title: "Recap ve learning goals (Week 13)"}
  - {line: 56, title: "Conversational agents"}
  - {line: 95, title: "Goal-based (task-based) dialogue agents"}
  - {line: 119, title: "Properties of human conversation"}
  - {line: 214, title: "Rule-based chatbots"}
  - {line: 345, title: "Corpus-based chatbots"}
  - {line: 535, title: "Frame-based (GUS) dialogue architecture"}
  - {line: 673, title: "The dialogue-state architecture"}
  - {line: 763, title: "Natural language generation (NLG)"}
  - {line: 810, title: "Evaluating dialogue systems"}
  - {line: 909, title: "Designing dialogue systems"}
  - {line: 966, title: "Learning goals (Week 13) — revisited"}
  - {line: 976, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 991, title: "Endüstride"}
  - {line: 999, title: "Pratik"}
  - {line: 1017, title: "Kaynaklar"}
---

## Week 13 — Conversational Agents (Chatbots and Dialogue Systems)

**Bu bölümde:**

- Conversational agent nedir; iki tür: **chatbot**'lar ve **goal-based (task-based) dialogue agent**'lar.
- İnsan konuşmasının özellikleri: turns, barge-in / end-pointing, speech (dialogue) acts, grounding, adjacency pairs, subdialogues, presequences, initiative, inference.
- Chatbot mimarileri: rule-based (ELIZA, PARRY) ve corpus-based (response by retrieval / by generation, hybrid: Chirpy Cardinal, XiaoIce, BlenderBot).
- Task-based sistemler: frame ve slot'lar, GUS mimarisi, domain/intent/slot filling; **dialogue-state architecture** (NLU, dialogue state tracker, dialogue policy, NLG).
- Değerlendirme (task success, slot error rate, insan değerlendirmesi) ve tasarım: user-centered design, Wizard of Oz, etik (safety, representational harm, privacy, Microsoft Tay).
- Kod: NLTK ELIZA, regex slot filling, sentence-transformers ile retrieval tabanlı cevap, Hugging Face chat pipeline'ı, slot error rate.

> Bu bölüm için öğrencinin kendi notu yok (not dosyası Week 9'daki CKY/PARSEVAL kısmında bitiyor); içerik Week 13 slaytlarından (J&M figürleri + FNLP at UoE) ve ilgili paper'lardan yazıldı.

### Recap ve learning goals (Week 13)

- Önceki haftalarda: Transformers, LLMs, decoder-only modeller, bidirectional modeller ve finetuning (pretraining data ile pretrained LM, finetuning data ile fine-tuned LM).
- Bu haftanın hedefleri:
    1. Conversational agent'ları tanımla.
    2. Chatbot'ların ve task-based agent'ların mimarilerini açıkla.
    3. Verilen frame'ler ve kullanıcı cevapları için **slot-filling** uygula.
    4. Chatbot cevaplarını kalite metrikleriyle değerlendir.
    5. Chatbot'ları etik ilkelere göre tasarla.

### Conversational agents

- Diğer adları: **dialogue systems**, **dialogue agents**, **chatbots**, ...
- İnsanlarla **konuşma (conversation)** yoluyla etkileşirler.
- Örnekler: **Alexa, Siri, Cortana** — akıllı evi yöneten, hava durumu söyleyen, müzik çalan, trivia soran, sohbet eden kişisel asistanlar.
- Artık kurumların da kendi chatbot'ları var — "herkesin bir tane var gibi."

#### İki tür dialogue agent

| | **Chatbots** | **Goal-based (task-based) dialogue agents** |
|---|---|---|
| Amaç | Informal, insan gibi sohbet (chit-chat) | Tek bir amaç: uçuş/restoran rezervasyonu, alarm kurmak |
| Kullanım | Eğlence; her gün yeni bir kullanım alanı çıkıyor | Arabalar, ev aletleri, müşteri hizmetleri |
| Konuşma uzunluğu | Uzun, açık uçlu | Kısa, görev bitince biter |
| Temsil | Konuşma geçmişi | **Frame**'ler: slot'lar ve değerleri |

- Bunu şöyle düşün: chatbot "seninle muhabbet eden arkadaş", task-based agent ise "seyahat acentesindeki görevli" — işi bitince konuşma da biter.
- Günümüzün LLM tabanlı asistanları (ChatGPT vb.) bu iki dünyayı birleştiriyor: hem açık uçlu sohbet ediyor hem de tool/function calling ile görev tamamlıyor.

#### Chatbot mimarileri — genel bakış

- NLP'de hemen her şey için iki tip sistem var: **rule-based** ya da **corpus-based**.
- **Rule-based**
    - **Pattern-action rules** → ELIZA (Weizenbaum, 1966).
    - Pattern-action + **mental model** → PARRY (Colby et al., 1971) — Turing testinin bir versiyonunu geçen ilk sistem.
- **Corpus-based**
    - **Information Retrieval** → XiaoIce (Zhou et al., 2020).
    - **Neural encoder-decoder** → BlenderBot (Roller et al., 2021).

- **BlenderBot örneği** (Facebook, Roller et al.): slayttaki konuşmada kullanıcı "Will you sing me a song?" diye soruyor; bot pastacılık hakkında bir şarkı öneriyor, "Sing Along with Mitch" melodisiyle söylemeyi teklif ediyor, "gün sonuna kadar yetiştiririm, ben öğretmenim, pek boş vaktim yok" diyerek bir **persona** uyduruyor ve sonunda nakaratı büyük harflerle "söylüyor". Akıcı ve eğlenceli ama bot'un söylediklerinin hiçbiri bir dünya bilgisine ya da gerçek bir kimliğe dayanmıyor.

![BlenderBot (Generative BST 9.4B) ile bir insan arasında çok turlu sohbet: bot ilgi alanı, görüş ve bilgi paylaşıyor.](../../../NLP/fig/nlpB_paper_roller2020_fig1.png)

> Figür: Roller et al. (2021), *Recipes for building an open-domain chatbot*, Figure 1 — [arXiv:2004.13637](https://arxiv.org/abs/2004.13637)

- Figürde soldaki gri balonlar paper yazarının, sağdaki mavi balonlar 9.4B parametreli modelin cevapları; yazarlar bu örneğin "cherry-picked" (seçilmiş iyi örnek) olduğunu açıkça belirtiyor.

- **XiaoIce örneği** (Microsoft, Zhou et al., 2020): Çince bir sohbette kullanıcı "Are you human?" diye soruyor, XiaoIce "benimle biraz daha sohbet edince anlarsın" diyor; "Aren't you an AI chatbot?" sorusuna "Ne olmuş? Sana karşı kayıtsız olmayacağım" diye cevap veriyor; "What functions do you have?" sorusuna "200'den fazla skill'im var, birini söyle" diyor. XiaoIce bir **empathetic social chatbot** olarak tasarlandı; hedefi uzun vadeli kullanıcı bağlılığı (conversation-turns per session, CPS).

### Goal-based (task-based) dialogue agents

- Kullanıcının **belirli bir problemi** çözmesine yardım eder; o göreve özelleşmiştir:
    - Timer kurmak
    - Uçuş rezervasyonu yapmak
    - Bir ürün satın almak
- Önceden tanımlanmış **frame**'ler kullanır: **slot**'lar ve **value**'lar.
- Frame = **kullanıcının niyetini (intention) temsil eden bir bilgi yapısı**.

#### The Frame

- Belirli tipte bilgiyle doldurulacak **slot**'lar kümesi.
- Her slot, kullanıcıya sorulacak bir **soru** ile ilişkilendirilir.

| Slot | Type | Question |
|---|---|---|
| ORIGIN | city | "What city are you leaving from?" |
| DEST | city | "Where are you going?" |
| DEP DATE | date | "What day would you like to leave?" |
| DEP TIME | time | "What time would you like to leave?" |
| AIRLINE | line | "What is your preferred airline?" |

- Sistemin işi: bu tablodaki boş slot'ları sorular sorarak doldurmak; hepsi dolunca veritabanına sorgu atmak.

### Properties of human conversation

- Chatbot'un **dialogue strategy**'sini gerçek insan konuşmalarına bakarak modelleriz.
- **Rule-based** bir travel agent chatbot'u dialogue flow'u takip eder ve slot'larını **information extraction rules** ile doldurur.
- **Corpus-based** bir chatbot ise nasıl cevap vereceğini **veriden öğrenir**.
- Örnek: bir müşteri (C) ile seyahat acentesi (A) arasındaki telefon konuşması:

![Müşteri (C) ve seyahat acentesi (A) arasında 20 turluk konuşma: tarih, şehir, saat, uçuş seçimi; A16–C17'de üst üste konuşma (#...#).](../../../NLP/fig/nlpB_travel_agent_dialogue.png)

#### Turns

- Bu örnekten hangi özellikleri çıkarabiliriz?
- **Turns** — her kişi sırayla konuşur (ideal olarak).
    - Bir oyun gibi! Literatürde bunlara bazen **dialogue games** denir.
    - Önceki örnekte **20 turn** var.
- Bazı turn'ler uzun (A10'daki üç uçuşun listesi), bazıları sadece "OK" kadar kısa (C13).
- Turn'leri modellemek hiç kolay değil:
    - Ne zaman konuşmalı, ne zaman durmalı, ne zaman **araya girmeli (interrupt)**?
    - İkisi aynı anda konuşursa ne olur? Örnekte A16 ve C17 üst üste biniyor (`#...#` ile işaretli kısım = **overlap**): acente "There's #two non-stops...#" derken müşteri "#Act... actually#, what day of the week is the 15th?" diye araya giriyor.
- Turn-taking'in klasik analizi: Sacks, Schegloff & Jefferson (1974).

#### Implications for conversational agents

- **Barge-in:** kullanıcının sistemin sözünü kesmesine izin vermek (sistem konuşurken kullanıcı konuşmaya başlarsa sistem susmalı).
- **End-pointing:** kullanıcının konuşmayı bitirip bitirmediğine karar vermek (cümle ortasındaki bir duraklama mı, yoksa turn bitti mi?).
- İnsanlar genelde verilen **ipuçlarını (cues)** iyi okur: ne zaman araya girilebileceğini ya da karşıdakinin cümlenin ortasında olduğunu anlar. Makineler için bu zor.

#### Language as action — speech acts

- Dialogue'daki her turn bir tür **eylemdir (action)**!
    - Wittgenstein (1953) ve Austin (1962).
- **Speech acts (dialogue acts)** — Bach & Harnish (1979) sınıflandırması:

![Bach & Harnish (1979) speech act sınıfları: Constatives, Directives, Commissives, Acknowledgments.](../../../NLP/fig/nlpB_speech_acts.png)

- **Constatives:** konuşanı bir şeyin doğru olduğuna bağlar (answering, claiming, confirming, denying, disagreeing, stating).
- **Directives:** karşıdakine bir şey yaptırma girişimi (advising, asking, forbidding, inviting, ordering, requesting).
- **Commissives:** konuşanı gelecekteki bir eyleme bağlar (promising, planning, vowing, betting, opposing).
- **Acknowledgments:** sosyal bir eylemle ilgili olarak dinleyiciye karşı tutumu ifade eder (apologizing, greeting, thanking, accepting an acknowledgment).
- Örnek: "And what time would you like to leave Pittsburgh?" bir **directive** (soru sormak); "OK I'll take the 5ish flight" bir **commissive**'e yakın (taahhüt); "Thank you" bir **acknowledgment**.

#### Grounding

- Bir konuşmaya ya da herhangi bir **ortak faaliyete (joint activity)** katılanlar **common ground** (ortak zemin) kurmalıdır.
- **Principle of closure:** Bir eylemi gerçekleştiren agent'lar, o eylemi başardıklarına dair **mevcut amaç için yeterli kanıta** ihtiyaç duyar (Clark, 1996; Norman, 1988).
- Konuşma da bir eylemdir! Konuşanlar birbirini **ground** etmelidir: "seni duydum ve anladım" sinyali vermelidir.
- Bunu şöyle düşün: asansör düğmesine bastığında **ışığın yanması** bir grounding sinyalidir — "isteğin alındı". Işık yanmazsa düğmeye tekrar tekrar basarsın. Konuşmada da "OK", "uh-huh" ya da karşıdakinin söylediğini tekrar etmek aynı işi görür.
- Travel agent örneğinden grounding:
    - A: "And you said returning on May 15th?" — C: "Uh, yeah, at the end of the day." — A: "OK" (**acknowledgment**)
    - C: "OK I'll take the 5ish flight on the night before on the 11th." — A: "On the 11th? OK." (**tekrar / repetition** ile grounding)
    - C: "...I need to travel in May." — A: "And, what day in May did you want to travel?" (**"And"** ile başlamak, önceki söyleneni kabul edip üstüne inşa ettiğini gösterir)

- **Grounding bilgisayarlar için de önemli!** (Cohen et al., 2004)
    - Grounding'siz: System: "Did you want to review some more of your profile?" — User: "No." — System: "What's next?"
    - Grounding'li: System: "Did you want to review some more of your profile?" — User: "No." — System: "**Okay**, what's next?"
    - Tek bir "Okay" kelimesi, kullanıcıya cevabının alındığını gösterir; ikinci versiyon kullanıcılara çok daha doğal geliyor.

#### Conversation structure

- **Adjacency pairs** (birbirini izleyen çiftler):
    - Question → Answer
    - Proposal → Acceptance / Rejection
    - Compliment → Downplayer ("Güzel ceket!" → "Eski bir şey aslında.")
- **Subdialogues** — ana konuşmanın içinde açılan küçük yan konuşmalar:
    - **Correction subdialogue** (travel agent örneği):
        - Agent: "OK. There's #two non-stops#"
        - Client: "#Act- actually#, what day of the week is the 15th?"
        - Agent: "It's a Friday."
        - Client: "Uh hmm. I would consider staying there an extra day til Sunday."
        - Agent: "OK...OK. On Sunday I have ..."
    - **Clarification subdialogue:**
        - User: "What do you have going to UNKNOWN WORD on the 5th?"
        - System: "Let's see, going where on the 5th?"
        - User: "Going to Hong Kong."
        - System: "OK, here are some flights..."
- **Presequences** — asıl istekten önce bir "ön soru":
    - User: "Can you make train reservations?"
    - System: "Yes I can."
    - User: "Great, I'd like to reserve a seat on the 4pm train to New York."

#### Taking conversational initiative

- Konuşmayı **sadece bir tarafın yönettiği** (o taraf soruyor, diğeri cevaplıyor) dialogue'ları chatbot'lar kolay takip eder.
    - **System-initiative:** sistem sorar, kullanıcı cevaplar (GUS gibi form doldurma).
    - **User-initiative:** kullanıcı sorar, sistem cevaplar (basit soru-cevap / arama).
- Ama insan konuşmalarının çoğu **mixed-initiative**'dir — inisiyatif taraflar arasında gidip gelir — ve bu chatbot'lar için çok zordur.
- Sadece user-initiative ya da sadece system-initiative sistemler kullanıcılar için **sinir bozucu, sıkıcı ve yorucu** olabilir.

#### Inference

- Çok zor bir problem: konuşmada **doğrudan söylenmeyen** bilgiyi bağlamdan çıkarmak.
    - Agent: "And, what day in May did you want to travel?"
    - Client: "OK, uh, I need to be there for a meeting that's from the 12th to the 15th."
- Müşteri bir tarih söylemedi! Agent'ın "toplantı 12'sinde başlıyorsa en geç 11'inde uçmalı" çıkarımını yapması gerekiyor (nitekim C11'de müşteri "the night before on the 11th" diyor).

### Rule-based chatbots

#### ELIZA (Weizenbaum, 1966)

- Klasik ELIZA konuşması (kullanıcı küçük harf, ELIZA büyük harf):
    - Men are all alike. → IN WHAT WAY
    - They're always bugging us about something or other. → CAN YOU THINK OF A SPECIFIC EXAMPLE
    - Well, my boyfriend made me come here. → YOUR BOYFRIEND MADE YOU COME HERE
    - He says I'm depressed much of the time. → I AM SORRY TO HEAR YOU ARE DEPRESSED
    - ...
    - You are like my father in some ways. → WHAT RESEMBLANCE DO YOU SEE
    - You are not very aggressive but I think you don't want me to notice that. → ...

#### ELIZA'nın hilesi

- **Rogerian psikolog** taklidi yapar.
- Hastanın söylediklerini **ona geri yansıtarak (reflecting)** hastayı konuşturur.
- Bu tür bir konuşma için **dünya bilgisine (world knowledge) gerek yoktur** — bu yüzden 1966'nın teknolojisiyle bile ikna edici.
    - Hasta: "I went for a long boat ride"
    - Psikolog: "Tell me about boats" — psikoloğun tekne nedir bilmesine gerek yok; konuşmayı sürdürmek için kelimeyi geri yansıtması yeterli.

#### ELIZA rules

- Her kural üç parçadan oluşur: **keyword**, **pattern** (decomposition rule) ve **list of transforms** (reassembly rules).
- Örnek:

```text
Keyword:    YOU
Pattern:    (0 YOU 0 ME)
Transforms: (WHAT MAKES YOU THINK I 3 YOU)
            (WHY DO YOU THINK I 3 YOU)
```

- `0` = "herhangi sayıda kelime" (Kleene star gibi). Pattern, cümleyi parçalara (constituent) böler; transform'daki `3`, pattern'in **3. parçasına** (ikinci `0`'a) karşılık gelir.
    - "You hate me" → parçalar: (1) boş, (2) YOU, (3) hate, (4) ME → "WHAT MAKES YOU THINK I HATE YOU".
- Ayrıntılar (Weizenbaum, 1966; J&M):
    - Keyword'ler **sıralıdır (ranked)**: cümlede birden fazla keyword varsa en yüksek rank'lı olanın kuralı uygulanır (ör. "everybody", "I"'dan daha spesifik ve daha yüksek rank'lı).
    - Hiçbir keyword eşleşmezse **default** cevap: "PLEASE GO ON", "THAT'S VERY INTERESTING", "I SEE".
    - **Memory** hilesi: "my" ile başlayan cümleler bir kuyruğa kaydedilir; sonra keyword bulunamadığında "EARLIER YOU SAID YOUR ..." diye geri getirilir.
    - Zamirler çevrilir: I ↔ YOU, MY ↔ YOUR (reflection).

- ELIZA'nın modern bir yeniden yazımı NLTK'da var: pattern'ler regex, `%1` ise yakalanan grup (Weizenbaum'daki `3` gibi).

```python
from nltk.chat.util import Chat, reflections
from nltk.termsec import safe_print

# a table of response pairs, where each pair consists of a
# regular expression, and a list of possible responses,
# with group-macros labelled as %1, %2.

pairs = (
    (
        r"I need (.*)",
        (
            "Why do you need %1?",
            "Would it really help you to get %1?",
            "Are you sure you need %1?",
        ),
    ),
```

> Kaynak: [nltk/chat/eliza.py](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/chat/eliza.py#L15-L30) — NLTK (develop, commit af02250), L15-L30

- Zamir çevirisi (`reflections`) ve `Chat` sınıfının kalbi:

```python
reflections = {
    "i am": "you are",
    "i was": "you were",
    "i": "you",
    "i'm": "you are",
    "i'd": "you would",
    "i've": "you have",
    "i'll": "you will",
    "my": "your",
    "you are": "I am",
    "you were": "I was",
    "you've": "I have",
    "you'll": "I will",
    "your": "my",
    "yours": "mine",
    "you": "me",
    "me": "you",
}
```

> Kaynak: [nltk/chat/util.py](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/chat/util.py#L17-L34) — NLTK (develop, commit af02250), L17-L34

```python
eliza_chatbot = Chat(pairs, reflections)


def eliza_chat():
    safe_print("Therapist\n---------")
    safe_print("Talk to the program by typing in plain English, using normal upper-")
    safe_print('and lower-case letters and punctuation.  Enter "quit" when done.')
    safe_print("=" * 72)
    safe_print("Hello.  How are you feeling today?")

    eliza_chatbot.converse()
```

> Kaynak: [nltk/chat/eliza.py](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/chat/eliza.py#L320-L330) — NLTK (develop, commit af02250), L320-L330

- Pratikte: `from nltk.chat.eliza import eliza_chatbot; eliza_chatbot.respond("I need a holiday")` → ör. "Why do you need a holiday?". `respond`, `pairs`'taki regex'leri **sırayla** dener ve **ilk eşleşen** kuralın cevaplarından rastgele birini seçer — yani NLTK'da ranking, listedeki sıra ile yapılıyor. Listenin sonundaki `(.*)` kuralı ELIZA'nın default cevaplarının karşılığı.

#### Ethical implications — anthropomorphism and privacy

- İnsanlar programa **duygusal olarak derinden bağlandı**.
- Bazı kullanıcılar ELIZA ile konuşurken **yalnız bırakılmak** istedi.
- Weizenbaum konuşmaları kaydetmek istedi, ama personel buna karşı çıktı çünkü ELIZA ile **özel (private) konuşmalar** yapmışlardı — üstelik bunlar sistemin nasıl çalıştığını bilen kişilerdi!
- Ders: **anthropomorphism** (makineye insan özelliği atfetme) ve **privacy** chatbot tasarımının ilk gününden beri var olan problemler. Bu "ELIZA effect" bugün LLM chatbot'larında çok daha güçlü.

#### PARRY (Colby et al., 1971) — clinical psychology focus

- **Şizofreninin (paranoid schizophrenia) hesaplamalı bir modeli.**
- ELIZA ile aynı pattern-response yapısı, ama:
    - Daha zengin **control structure**,
    - Daha iyi **language understanding** yetenekleri,
    - Bir **mental state modeli**, vb.
- **Affect variables:**
    - **Fear** (korku)
    - **Anger** (öfke)
    - **Mistrust** (güvensizlik)
- Tüm değişkenler düşük başlar ve kullanıcının cevaplarına göre değişir → PARRY konuşma ilerledikçe **daha öfkeli ya da daha korkmuş** hâle gelebilir. (Ör. kullanıcı onu suçlayan bir şey söylerse anger artar; konu PARRY'nin "takıntılarına" — mafya, bahis — gelirse fear artar.)
- **Turing testinin bir versiyonunu geçen ilk sistem!** (Colby et al., 1972)
    - Psikiyatristler, PARRY ile yapılan görüşmelerin metinlerini, paranoid şizofreni teşhisi konmuş gerçek hastalarla yapılan görüşmelerden **ayırt edemedi**.
    - Normalde Turing testi konuşma (ses) ve görsel aldatmayı da içerebilir; bu sadece **text** üzerindeydi ve sınırlı bir alan (paranoid hasta görüşmesi) için yapıldı.
    - Yine de oldukça büyük bir adım!

### Corpus-based chatbots

- **İki mimari:**
    - **Response by retrieval:** bir corpus'tan **information retrieval** ile hazır bir cevap çek.
    - **Response by generation:** bir **LM** ya da **encoder-decoder** ile cevabı üret.
- İkisi de **chat history'yi (konuşma geçmişi)** dikkate alarak **tek bir cevap** üretir.

#### Corpora

- Adından da belli: **corpus** gerektirirler.
- Modern corpus-based chatbot'lar **çok veri-yoğundur**: yüz milyonlarca ya da milyarlarca kelime!
- **Conversation data** kaynakları:
    - İnsan-insan konuşmalarından veri madenciliği.
    - Gönüllüler arasındaki **telefon konuşmalarının transkriptleri** (ör. Switchboard).
    - **Film diyalogları** (ör. OpenSubtitles).
    - Belirli bir görev için konuşan **crowdworker**'lar (ör. EmpatheticDialogues, Topical-Chat, Blended Skill Talk).
    - Sosyal medyadaki herkese açık postlardan **pseudo-conversation**'lar (Reddit, Twitter thread'leri).
        - **PII'ları (personally identifiable information) temizlediğinden emin ol!**

#### Response by retrieval: classic IR

- TF-IDF'i konuşmuştuk (Week 6). Burada **TF-IDF vektörlerinin cosine similarity**'sini kullanırız.
- Bir kullanıcı turn'ü $q$ ve bir training corpus $C$ verildiğinde, $C$'deki $q$'ya **en benzer** turn $r$'yi bul ve cevap olarak döndür:

$$
\text{response}(q, C) = \underset{r \in C}{\operatorname{argmax}} \; \frac{q \cdot r}{\lVert q \rVert \, \lVert r \rVert}
$$

- $q$ ve $r$ burada TF-IDF vektörleri; kesir cosine similarity.
- Varyant: $q$'ya en benzer **turn**'ü bulup onun **arkasından gelen** cevabı döndürmek (corpus'ta (turn, response) çiftleri varsa).

#### Response by retrieval: neural IR

- Classic IR'a benzer, ama **cosine TF-IDF yerine BERT dot product** kullanırız.
- **İki encoder** eğitilir: biri query $q$ için, biri cevap $r$ için (**bi-encoder**):

$$
h_q = \text{BERT}_Q(q)[\text{CLS}], \qquad h_r = \text{BERT}_R(r)[\text{CLS}]
$$

$$
\text{response}(q, C) = \underset{r \in C}{\operatorname{argmax}} \; h_q \cdot h_r
$$

- $h_q$ ve $h_r$, iki encoder'ın [CLS] token'ındaki çıktı vektörleri; skor bunların dot product'ı.
- Avantaj: corpus'taki tüm $h_r$'ler **önceden hesaplanıp** indekslenebilir (FAISS gibi), sorgu anında sadece $h_q$ hesaplanır.
- BlenderBot'un retrieval bileşeni bu fikrin bir uzantısı olan **Poly-encoder**'ı kullanıyor: context'i tek vektör yerine $m$ "code" vektörüyle özetleyip aday cevabın embedding'i ile attention yapıyor.

![Poly-encoder: context encoder çıktıları m adet query code ile attention'dan geçip aday cevap embedding'iyle birleşiyor; skor dot product.](../../../NLP/fig/nlpB_paper_roller2020_fig2.png)

> Figür: Roller et al. (2021), *Recipes for building an open-domain chatbot*, Figure 2 (mimari: Humeau et al., 2020) — [arXiv:2004.13637](https://arxiv.org/abs/2004.13637)

- Figürde sağdaki **Candidate Encoder** her aday cevabı tek vektöre (Cand emb) indiriyor; soldaki **Context Encoder** konuşma geçmişini kodluyor; en üstte skor, iki vektörün dot product'ı.

- Retrieval tabanlı cevap seçimi, sentence-transformers ile (corpus = olası cevaplar, query = kullanıcı turn'ü):

```python
import torch

from sentence_transformers import SentenceTransformer

embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Corpus with example documents
corpus = [
    "Mars rovers are robotic vehicles designed to travel on the surface of Mars ...",
    "Renewable energy sources include solar, wind, hydro, and geothermal power ...",
]
# Use "convert_to_tensor=True" to keep the tensors on GPU (if available)
corpus_embeddings = embedder.encode_document(corpus, convert_to_tensor=True)

# Query sentences:
queries = [
    "What technology is used for modern space exploration?",
]

# Find the closest 5 sentences of the corpus for each query sentence based on cosine similarity
top_k = min(5, len(corpus))
for query in queries:
    query_embedding = embedder.encode_query(query, convert_to_tensor=True)

    # We use cosine-similarity and torch.topk to find the highest 5 scores
    similarity_scores = embedder.similarity(query_embedding, corpus_embeddings)[0]
    scores, indices = torch.topk(similarity_scores, k=top_k)
```

> Kaynak: [examples/.../semantic-search/semantic_search.py](https://github.com/UKPLab/sentence-transformers/blob/49295cdf06485b4e1199c02baea486da506effa2/examples/sentence_transformer/applications/semantic-search/semantic_search.py#L10-L45) — UKPLab/sentence-transformers (commit 49295cd), L10-L45; corpus ve query listeleri kısaltılarak uyarlanmıştır (satır uzunluğu için cümleler "..." ile kırpıldı).

- Chatbot'a uyarlamak için `corpus` yerine geçmiş konuşmalardaki cevapları koyarsın; `indices[0]` en iyi cevabın indeksi. `all-MiniLM-L6-v2` tek bir encoder'ı hem query hem corpus için kullanıyor (paylaşılan ağırlıklı bi-encoder).

#### Response by generation

- **Encoder-decoder** ile üret:
    - Her token'ı **query'yi ve önceki cevapları** dikkate alarak üret (Week 11–12'deki seq2seq / decoder mantığı):

$$
P(r \mid q) = \prod_{t=1}^{|r|} P(r_t \mid r_1, \dots, r_{t-1}, q)
$$

- $r_t$: cevabın $t$. token'ı; $q$: kullanıcı turn'ü (veya bütün konuşma geçmişi).
- **Daha uzun context kullan — bütün konuşmayı** encoder'a ver:

![Response by generation: encoder tüm konuşma geçmişini ([U:] / [S:] turn'leri) okur, decoder cevabı üretir: "That is quite an accomplishment and you should be proud!"](../../../NLP/fig/nlpB_response_generation.png)

- **Alternatif:** önceden eğitilmiş bir **LLM'i konuşma verisiyle finetune** etmek.
    - **Chirpy Cardinal** (Paranjape et al., 2020): **GPT-2**'yi **EmpatheticDialogues** veri setinde (Rashkin et al., 2019) finetune ediyor.

- Bugünkü karşılığı: **instruction/chat-tuned** bir LLM'e konuşma geçmişini `role`/`content` mesaj listesi olarak vermek. Model her seferinde **bütün geçmişi** görür; cevabını geçmişe ekleyip devam edersin:

```python
chat = [
    {"role": "system", "content": "You are a helpful science assistant."},
    {"role": "user", "content": "Hey, can you explain gravity to me?"}
]
```

```python
import torch
from transformers import pipeline

pipeline = pipeline(task="text-generation", model="HuggingFaceTB/SmolLM2-1.7B-Instruct",
                    dtype="auto", device_map="auto")
response = pipeline(chat, max_new_tokens=512)
print(response[0]["generated_text"][-1]["content"])
```

```python
chat = response[0]["generated_text"]
chat.append(
    {"role": "user", "content": "Woah! But can it be reconciled with quantum mechanics?"}
)
response = pipeline(chat, max_new_tokens=512)
print(response[0]["generated_text"][-1]["content"])
```

> Kaynak: [Chat basics — Hugging Face Transformers docs](https://huggingface.co/docs/transformers/conversations) — [huggingface/transformers, docs/source/en/conversations.md, L60-L92](https://github.com/huggingface/transformers/blob/ee3e864edae097f0341245dcd172e7d504e668ad/docs/source/en/conversations.md#L60-L92); `pipeline(...)` satırı 100 karakter sınırı için ikiye bölünerek uyarlanmıştır.

- Dikkat: model **state tutmaz** — "hafıza", her turn'de bütün `chat` listesinin yeniden gönderilmesidir. Konuşma context window'u aşınca eski turn'leri kırpman ya da özetlemen gerekir.

#### Ongoing research problem: repetitive and boring neural chatbots

- Neural chatbot'lar **tekrarcı ve sıkıcı** olabilir. İki klasik örnek (iki bot birbiriyle konuşuyor; Li et al., 2016):
    - A: "Where are you going?" — B: "I'm going to the restroom." — A: "See you later." — B: "See you later." — A: "See you later." — B: "See you later." ... (**sonsuz döngü**)
    - A: "How old are you?" — B: "I'm 16." — A: "16?" — B: "I don't know what you are talking about." — A: "You don't know what you are saying." — B: "I don't know what you are talking about." — A: "You don't know what you are saying." ...
- Nedeni: MLE ile eğitilen modeller **yüksek olasılıklı, genel (generic)** cevapları ("I don't know", "See you later") tercih eder; beam search bunu daha da kötüleştirir.
- Çözüm denemeleri: diversity-promoting objective'ler, RL ile uzun vadeli ödül (Li et al., 2016), n-gram **beam blocking**, **unlikelihood training**, top-k / nucleus sampling (Week 12), minimum cevap uzunluğu (BlenderBot'ta engagingness'i ciddi artırıyor).

#### Hybrid architectures

- Sadece diyaloglarla değil, **bilgilendirici metinlerle (informative text)** de eğitilebilir / desteklenebilir.
- **Chirpy Cardinal** (Stanford'un Alexa Prize socialbot'u):
    - GPT-2, **EmpatheticDialogues** üzerinde finetune edilmiş (Neural Chat).
    - GPT-2, **Wikipedia içeriğini paraphrase** etmek için finetune edilmiş (Wiki response generator — bilgiyi sohbet diline çeviriyor).
    - **Rule-based** film/müzik generator'ları — bir film ya da bir müzisyen hakkında **scripted** (senaryolu) konuşmalar.
- Slayttaki örnek konuşma (her bot cevabını hangi response generator'ın ürettiği köşeli parantezde):

| # | Utterance | Entity | Commentary |
|---|---|---|---|
| 1 | User: let's chat / Bot: "Hi, this is an Alexa Prize Socialbot... Is it all right if I ask for your name?" [Launch] | None | Launch, konuşmayı başlatmak için FORCE_START cevabı verir. |
| 2 | User: my name is chris / Bot: "Well it's nice to meet you, Chris!..." [Launch] "...What are your plans for the rest of today?" [Neural Chat] | None | Launch, bir prompt gerektiren STRONG_CONTINUE cevabı verir; prompt'u Neural Chat sağlar (scripted transition). |
| 3 | User: hang out with my friends / Bot: "That sounds great... What will you do together?" [Neural Chat] | None | Neural Chat, STRONG_CONTINUE öncelikli bir GPT-2 cevabı üretir. |
| 4 | User: maybe watch a movie / Bot: "Me too! I love watching movies..." [Movies] | Film | Movies, "movie" keyword'ünü yakalar, FORCE_START verir (Neural Chat'i ezer); current entity = Film. |
| 5 | User: i saw the matrix / Bot: "Nice! Did you like The Matrix?" [Movies] | The Matrix | Entity Linker ve Entity Tracker, *The Matrix*'i current entity yapar. |
| 6 | User: i loved it neo is amazing / Bot: "Oooh, yeah, I agree. Hey, isn't Keanu Reeves in that movie?..." [Movies] | Keanu Reeves | Movies, current entity'yi *Keanu Reeves* yapar. |
| 7 | User: i want to talk about something else | None | Navigational Intent **negative intent** yakalar; Entity Tracker current entity'yi reddeder. |

![Chirpy Cardinal genel sistem tasarımı: ASR → NLP pipeline (entity linker, dialogue act classifier) → response generator'lar (Launch, Wiki, Opinion, Neural Chat, ...) → dialogue manager (priority ranking, entity tracker) → TTS.](../../../NLP/fig/nlpB_paper_paranjape2020_fig1.png)

> Figür: Paranjape et al. (2020), *Neural Generation Meets Real People: Towards Emotionally Engaging Mixed-Initiative Conversations*, Figure 1 — [arXiv:2008.12348](https://arxiv.org/abs/2008.12348)

- Figürde ortadaki sütun her turn'de **tüm response generator'lardan** cevap topluyor; dialogue manager bunları **priority** (FORCE_START, STRONG_CONTINUE, ...) ile sıralıyor; cevap bir soruyla bitmiyorsa sağdaki sütundan bir **prompt** ekleniyor. Yani hybrid = kurallar + neural generation + retrieval (Wikipedia) bir arada.

- **XiaoIce** da benzer şekilde hybrid: core chat (retrieval + neural generator), 200+ skill ve bir **empathetic computing** modülü.

![XiaoIce sistem mimarisi: user experience layer, conversation engine layer (core chat, skills, empathetic computing, dialogue manager) ve data layer.](../../../NLP/fig/nlpB_paper_zhou2020_fig4.png)

> Figür: Zhou et al. (2020), *The Design and Implementation of XiaoIce, an Empathetic Social Chatbot*, Figure 4 — [arXiv:1812.08989](https://arxiv.org/abs/1812.08989)

- Figürün ortasındaki **Dialogue Manager**, bir **Global State Tracker** ve hangi skill'in çalışacağını seçen bir **Dialogue Policy** içeriyor — task-based sistemlerdeki dialogue-state mimarisinin (aşağıda) chatbot'a uyarlanmış hâli.

#### Chatbots: pros and cons

- **Pro:** eğlenceli ve dar (narrow) görevler için iyi.
- **Con:**
    - Gerçekten **anlamıyorlar** — ve **anlıyormuş gibi görünmeleri** başlı başına bir problem!
    - **Rule-based** chatbot'lar pahalı (kuralları elle yazmak çok emek).
    - **IR-based** chatbot'lar ancak **training data'ları kadar iyi** olabilir.
    - **Garbage-in, garbage-out.**
    - **Microsoft Tay** vakası (aşağıda, etik kısmında).

### Frame-based (GUS) dialogue architecture

- Diğer adı: **task-based dialogue agents**.
- İlk kez **GUS** sisteminde önerildi (Bobrow et al., 1977) — bugün hâlâ Siri/Alexa/Google Assistant'ın çekirdeğindeki fikir.
- **Kullanıcı niyetini temsil eden bir bilgi yapısı** (frame).
- Bir ya da daha fazla **frame** — değerli **slot**'lar.
- Bir **slot kümesi** — verilen tipte bilgiyle doldurulur.
- Her slot kullanıcıya sorulacak bir **soruyla** ilişkilidir.
- **Domain ontology:** hangi frame'ler, hangi slot'lar, slot değerlerinin tipleri ve olası değerleri.
- 1977'den bir GUS konuşması (seyahat planlama):

```text
GUS:    Hello. My name is GUS. I can help you plan a simple trip by air.
        Where do you want to go ?
Client: I want to go to San Diego on May 28
GUS:    What time do you want to leave?
Client: I must be in San Diego before 10 am
GUS:    Would you like P.S.A. flight 102 that arrives at 9.15 am ?
Client: What is the next flight ?
GUS:    Air California flight 310 that leaves at 8.30am and arrives at 10.00am
Client: I'll take the first one
GUS:    In what name should I make a reservation, please?
Client: Dan Bobrow
GUS:    I have confirmed the following flight: P.S.A. flight 102 on Wednesday
        May 28 from San Jose to San Diego that leaves at 7.30 am and arrives at 9.15 am.
GUS:    What date do you want to return on ?
Client: On Friday in the evening.
GUS:    Would you like the flight that leaves at 7.45 pm ?
Client: That's fine.
GUS:    I have confirmed the following flight: P.S.A. flight 307 on Friday May 30
        from San Diego to San Jose that leaves at 7.45 pm and arrives at 9.30 pm
        Thank you for calling. Goodbye
```

- Dikkat: "I must be in San Diego before 10 am" bir **inference** gerektiriyor (DEP TIME değil, varış kısıtı); "What is the next flight?" ve "I'll take the first one" ise **anaphora** / referans çözümü.

#### Control structure for GUS frame architecture

- Sistemin frame'leri var ve bu slot'ları **doldurmak amacıyla** kullanıcıya sorular sorar.
- **Frame dolunca veritabanı sorgusu yap.**
- Kullanıcı tek cümlede **birden fazla slot** doldurabilir — sistem bunları hep birlikte yakalamalı:
    - "I want a flight from San Francisco to Denver one way leaving after five p.m. on Tuesday."
    - → ORIGIN = San Francisco, DEST = Denver, (one way), DEP TIME = after 17:00, DEP DATE = Tuesday.
- Sonra sadece **boş kalan** slot'ları sorar.

#### GUS systems have multiple frames

- Araç ya da otel rezervasyonu frame'leri.
- Genel rota bilgisi frame'i (ör. "How far is Denver from here?").
- **Frame detection:**
    - Sistem, kullanıcının **hangi frame'in hangi slot'unu** doldurduğunu tespit etmeli.
    - Dialogue kontrolünü **o frame'e geçirmeli**.
- Her zaman kolay değil!
- Üç alt görev:
    - **Domain classification** — weather, flight, timers, ...
    - **Intent determination** — find a movie, show flight, set a timer, ...
    - **Slot filling** — asıl slot'ları ve doldurucularını (filler) çıkar.
- Örnekler:

```text
Show me morning flights from Boston to SF on Tuesday.

DOMAIN:       AIR-TRAVEL
INTENT:       SHOW-FLIGHTS
ORIGIN-CITY:  Boston
ORIGIN-DATE:  Tuesday
ORIGIN-TIME:  morning
DEST-CITY:    San Francisco
```

```text
Wake me tomorrow at six.

DOMAIN:  ALARM-CLOCK
INTENT:  SET-ALARM
TIME:    2017-07-01 0600-0800
```

- Dikkat: "SF" → "San Francisco" ve "tomorrow at six" → somut bir tarih/saat: slot değerleri ontolojideki **normal forma** çevrilir (normalization). Alarm örneğinde "six" bir zaman aralığı olarak temsil edilmiş (slaytta/J&M'de olduğu gibi).

#### How to fill slots? (rule-based)

- **Rule-based** yöntemler: **regular expression** kuralları yaz.
    - SET-ALARM intent'i için: `Wake me (up) | set (the|an) alarm | get me up`
- Week 2'deki regex bilgisi burada doğrudan iş görüyor:

```python
import re

FRAME = {"ORIGIN": None, "DEST": None, "DEP_DATE": None}
QUESTIONS = {
    "ORIGIN": "What city are you leaving from?",
    "DEST": "Where are you going?",
    "DEP_DATE": "What day would you like to leave?",
}
ALARM_INTENT = re.compile(r"\b(wake me( up)?|set (the|an) alarm|get me up)\b", re.I)
RULES = {
    "ORIGIN": re.compile(r"\bfrom ([A-Z][a-z]+(?: [A-Z][a-z]+)*)"),
    "DEST": re.compile(r"\bto ([A-Z][a-z]+(?: [A-Z][a-z]+)*)"),
    "DEP_DATE": re.compile(r"\bon (Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)"),
}


def fill_slots(utterance, frame):
    for slot, pattern in RULES.items():
        m = pattern.search(utterance)
        if m and frame[slot] is None:
            frame[slot] = m.group(1)
    return frame


def next_question(frame):
    for slot, value in frame.items():
        if value is None:
            return QUESTIONS[slot]
    return None  # frame dolu -> veritabanı sorgusu


print(bool(ALARM_INTENT.search("Please wake me up at six")))  # True
frame = fill_slots("I want a flight from San Francisco to Denver on Tuesday", dict(FRAME))
print(frame)                 # {'ORIGIN': 'San Francisco', 'DEST': 'Denver', 'DEP_DATE': 'Tuesday'}
print(next_question(frame))  # None
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (GUS tarzı control structure: slot'ları regex ile doldur, boş olanı sor).

#### Generate responses (template-based)

- **Template-based generation:** göreve göre **önceden yazılmış** cevap string'leri.
    - "Hello, how can I help you?"
    - "What time do you want to leave CITY-ORIG?" → `CITY-ORIG` slot değeriyle doldurulur ("What time do you want to leave Boston?").

#### Frame-based: pros and cons

- Rule-based olduğu için **high precision**; domain dar ise **iyi coverage** sağlayabilir.
- Kuralları oluşturmak **pahalı ve yavaş** olabilir.
- **Recall problemleri** olabilir: kullanıcı, kural yazarının aklına gelmeyen bir şekilde konuşursa ("I gotta be in Denver by Tuesday") kural yakalamaz.

### The dialogue-state architecture

- Diğer adı: **belief-state architecture**.
- Frame-based mimarinin **daha sofistike** bir versiyonu.
- **Dialogue act**'leri var, **daha fazla ML** kullanıyor, **daha iyi generation** yapıyor.
- Modern araştırma sistemlerinin temeli; endüstriyel sistemlere de giriyor.

![Dialogue-state mimarisi (Williams et al., 2016): ASR → SLU (n-best slot hipotezleri) → Dialog State Tracker (olasılıklı state'ler) → Dialog Policy (act: confirm, from: downtown) → NLG ("FROM DOWNTOWN, IS THAT RIGHT?") → TTS.](../../../NLP/fig/nlpB_dialogue_state_arch.png)

- Figürü adım adım okursak:
    - **ASR** konuşmayı metne çevirir ama emin değildir: "LEAVING FROM DOWNTOWN" 0.6, "LEAVING AT ONE P M" 0.2, "ARRIVING AT ONE P M" 0.1 (**n-best list**).
    - **SLU** bunları slot'lara çevirir: {from: downtown} 0.5, {depart-time: 1300} 0.3, {arrive-time: 1300} 0.1.
    - **DST** birden fazla olası state tutar (from: downtown, to: airport, confirmed: no, score 0.65; diğerleri 0.15, 0.10) — bu yüzden "belief state".
    - **Policy**, en iyi state'e bakıp "emin değilim, doğrulayayım" der: `act: confirm, from: downtown`.
    - **NLG** bunu cümleye çevirir: "FROM DOWNTOWN, IS THAT RIGHT?" → **TTS** seslendirir.

#### Components in a dialogue-state architecture

- **NLU:** kullanıcının cümlesinden slot doldurucularını **machine learning** ile çıkarır.
- **Dialogue State Tracker (DST):** dialogue'un **mevcut durumunu** tutar (şimdiye kadar hangi slot'lar ne ile dolduruldu, kullanıcının son dialogue act'i ne).
- **Dialogue policy:** sistemin bundan sonra **ne yapacağına / ne söyleyeceğine** karar verir.
    - GUS policy'si: frame dolana kadar soru sor, sonra sonucu bildir.
    - Daha sofistike: soruya ne zaman **cevap vereceğini**, ne zaman **clarification sorusu** soracağını, ne zaman **confirm** edeceğini bilmek, vb.
- **NLG:** daha doğal, daha az template'li cümleler üretir.

#### Dialogue acts

- **Speech act** ve **grounding** fikirlerini **tek bir temsilde** birleştirir.
- Young et al. (2010) restoran öneri sisteminden örnek:

| | Utterance | Dialogue act |
|---|---|---|
| U | Hi, I am looking for somewhere to eat. | `hello(task = find, type=restaurant)` |
| S | You are looking for a restaurant. What type of food do you like? | `confreq(type = restaurant, food)` |
| U | I'd like an Italian somewhere near the museum. | `inform(food = Italian, near=museum)` |
| S | Roma is a nice Italian restaurant near the museum. | `inform(name = "Roma", type = restaurant, food = Italian, near = museum)` |
| U | Is it reasonably priced? | `confirm(pricerange = moderate)` |
| S | Yes, Roma is in the moderate price range. | `affirm(name = "Roma", pricerange = moderate)` |
| U | What is the phone number? | `request(phone)` |
| S | The number of Roma is 385456. | `inform(name = "Roma", phone = "385456")` |
| U | Ok, thank you goodbye. | `bye()` |

- `confreq` = **confirm + request**: sistem hem "restoran arıyorsun" diye **ground** ediyor (implicit confirmation) hem de yeni bir slot (food) **soruyor** — speech act + grounding tek temsilde.
- Bir dialogue act = **act tipi** (inform, request, confirm, affirm, ...) + **slot=value argümanları**.

#### Slot filling: machine learning

- Kullanıcı cümleleriyle hangi slot'ların dolduğunu nasıl bileceğiz?
- **Machine learning classifier**'ları yardımcı olabilir.
- Etiketlenmiş cümleler kümesi verildiğinde, cümleyi slot'lara eşleyen bir classifier kur.
- Bu **çok fazla etiketli veri** gerektirir! (ör. ATIS, SNIPS, MultiWOZ veri setleri)

#### Slot filling — contextual embeddings

- Slot filling'i **sequence labeling** olarak modelle — NER'deki **BIO tagging**'in aynısı (Week 7):
    - `I want to fly to San Francisco on Monday afternoon please`
    - `O O O O O B-DES I-DES O B-DEPTIME I-DEPTIME O`
    - Son `<EOS>` token'ına **domain + intent** etiketi (ör. `AIRLINE-SHOWFLIGHT`) verilir — böylece domain classification, intent detection ve slot filling **tek modelde** birleşir.
- Mimari: kelimeler **pretrained encoder (BERT)**'dan geçer → her pozisyonda contextual encoding → **classifier + softmax** → BIO tag:

$$
\hat{y}_i = \operatorname{softmax}(W h_i + b), \qquad h_i = \text{BERT}(w_1, \dots, w_n)_i
$$

- $h_i$: $i$. token'ın contextual embedding'i; $W$, $b$: tag sayısı kadar çıktılı lineer katman; $\hat{y}_i$: BIO tag'leri üzerindeki dağılım.

![Slot filling: girdi kelimeleri bir encoder'dan geçiyor, her pozisyonda classifier + softmax bir BIO tag üretiyor (B-DES, I-DES, O, B-DTIME); <EOS> pozisyonu domain+intent (d+i) tahmin ediyor.](../../../NLP/fig/nlpB_book_slp3_figK3.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Appendix K "Frame-based Dialogue Systems", Figure K.3 — [web.stanford.edu/~jurafsky/slp3/K.pdf](https://web.stanford.edu/~jurafsky/slp3/K.pdf)

- Etiketleme bitince her slot için filler string'i tag'lerden çıkarılır ("San Francisco") ve ontolojideki normal forma çevrilir (ör. "SF", "SFO", "San Francisco" → `SFO`).
- Kod olarak bu, NER ile **birebir aynı**: Hugging Face `AutoModelForTokenClassification` / `pipeline("ner")` — örnek ve kaynak için Week 7 NER bölümündeki token classification koduna bak; sadece etiket kümesi (B-DES, I-DES, B-DEPTIME, ...) farklı.

#### Dialogue state tracker

- Örnek: Mrkšić et al. (2017), *Neural Belief Tracker: Data-Driven Dialogue State Tracking* (ACL).

![Neural Belief Tracker örneği: her kullanıcı turn'ünden sonra dialogue state güncelleniyor — inform(price=cheap) → inform(price=cheap, food=Thai, area=centre) → ...; request(address).](../../../NLP/fig/nlpB_paper_mrksic2017_fig1.png)

> Figür: Mrkšić et al. (2017), *Neural Belief Tracker: Data-Driven Dialogue State Tracking*, Figure 1 — [arXiv:1606.03777](https://arxiv.org/abs/1606.03777)

- Figürde altı çizili kelimeler ("cheaper" → `price=cheap`, "downtown" → `area=centre`) **rephrasing**'ler: kullanıcı ontolojideki değeri birebir söylemiyor; tracker'ın bunu anlaması gerekiyor. State **kümülatif**: önceki slot'lar korunuyor, yeni turn sadece ekliyor.
- DST'nin görevi: **hem frame'in mevcut durumunu hem de kullanıcının en son dialogue act'ini** belirlemek.
- Dialogue act'ler slot'lar ve değerler üzerinde bazı **kısıtlar** koyar.
- **Dialogue act detection ve slot filling birlikte** yapılır:
    - "I'd like Cantonese food near the Mission district"
    - → `inform(food=cantonese, area=mission)`
- Act tipi (inform) için **1-of-N supervised classification**.
- **Mevcut cümlenin encoding'i + önceki dialogue act'ler** üzerine kurulur.

### Natural language generation (NLG)

- NLG iki aşamada modellenir:
    - **Content planning** (ne söylenecek)
    - **Sentence realization** (nasıl söylenecek)
- Hangi speech act'in üretileceğine **policy**'ler karar verir.
- Policy'ler bir sonraki act'e karar verirken **konuşma geçmişini ve dialogue state'i** kullanır.

#### Sentence realization

- Bir sonraki act seçilip slot'lar doldurulduktan sonra **sentence realizer** olası cevapları üretir.
- Örnek act: `recommend(restaurant name = Au Midi, neighborhood = midtown, cuisine = french)`
    - → "Au Midi is in Midtown and serves French food."
    - → "There is a French restaurant in Midtown called Au Midi."
- **Training data toplamak kolay değil** — her restoran / her özellik için örnek cümle göremeyiz.
- Generalization'ı iyileştirmenin yaygın yolu: **delexicalization** — training set'te slot değerlerini temsil eden kelimeleri **generic placeholder token** ile değiştirmek:
    - "Au Midi is in Midtown and serves French food." → "`restaurant_name` is in `neighborhood` and serves `cuisine` food."
- Sonra **frame → delexicalized sentence** eşlemesi bir **encoder-decoder** ile öğrenilir:
    - Input: `RECOMMEND service: decent cuisine: null`
    - Output: `restaurant_name has decent service`
    - **Relexicalize:** placeholder'ı gerçek değerle doldur → "**Au Midi** has decent service".

![Encoder-decoder sentence realizer: encoder dialogue act ve slot'ları (RECOMMEND service: decent cuisine: null) okur, decoder delexicalized cümleyi ([name] has decent service) üretir.](../../../NLP/fig/nlpB_book_slp3_figK9.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Appendix K, Figure K.9 — [web.stanford.edu/~jurafsky/slp3/K.pdf](https://web.stanford.edu/~jurafsky/slp3/K.pdf)

```python
def delexicalize(sentence, slots):
    for slot, value in slots.items():
        sentence = sentence.replace(value, f"[{slot}]")
    return sentence


def relexicalize(template, slots):
    for slot, value in slots.items():
        template = template.replace(f"[{slot}]", value)
    return template


slots = {"name": "Au Midi", "neighborhood": "Midtown", "cuisine": "French"}
train = "Au Midi is in Midtown and serves French food."
print(delexicalize(train, slots))  # [name] is in [neighborhood] and serves [cuisine] food.
print(relexicalize("[name] has decent service", slots))  # Au Midi has decent service
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (delexicalization / relexicalization adımları).

### Evaluating dialogue systems

- **Task-based dialogue:**
    - Esas olarak **task performance** ölçülür.
    - Uçuş rezervasyonu → **doğru uçuşu mu** ayırttı?
- **Chatbot'lar:**
    - Esas olarak **insan değerlendirmesi (human evaluation)** ile.
    - Cevap beklenen gibi ve iyi miydi?

#### Task-based system evaluation

1. **End-to-end evaluation (task success)** — **task error rate / task success rate**: sistemin doğru uçuşu ayırttığı ya da takvime doğru etkinliği koyduğu sohbetlerin oranı.
2. **Slot error rate** (bir cümle için):

$$
\text{Slot Error Rate} = \frac{\#\,\text{inserted / deleted / substituted slots}}{\#\,\text{total reference slots for sentence}}
$$

- Payda: referanstaki (doğru) slot sayısı; pay: eklenen, silinen veya yanlış doldurulan slot sayısı — WER'in (word error rate) slot versiyonu.

#### Slot error rate örneği

- Cümle: "Make an appointment with Chris at 10:30 in Gates 104"
- Sistemin çıkardığı:

| Slot | Filler |
|---|---|
| PERSON | Chris |
| TIME | 11:30 a.m. |
| ROOM | Gates 104 |

- TIME yanlış (10:30 yerine 11:30) → 1 substitution, 3 referans slot → **slot error rate = 1/3**.
- **Task success:** sonunda takvime **doğru toplantı** eklendi mi? (Burada hayır — saat yanlış.)

```python
def slot_error_rate(reference, hypothesis):
    substituted = sum(1 for s in reference if s in hypothesis and hypothesis[s] != reference[s])
    deleted = sum(1 for s in reference if s not in hypothesis)
    inserted = sum(1 for s in hypothesis if s not in reference)
    return (substituted + deleted + inserted) / len(reference)


ref = {"PERSON": "Chris", "TIME": "10:30", "ROOM": "Gates 104"}
hyp = {"PERSON": "Chris", "TIME": "11:30", "ROOM": "Gates 104"}
print(slot_error_rate(ref, hyp))  # 0.333...
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (J&M'deki slot error rate tanımının doğrudan uygulaması).

#### Human-based evaluation

- **Participant evaluation:** chatbot ile **konuşan kişi** bir skor verir.
- **Observer evaluation:** bir insan/chatbot konuşmasının **transkriptini okuyan üçüncü kişi** skor verir. (BlenderBot'un kullandığı **ACUTE-Eval** bunun karşılaştırmalı bir versiyonu: annotator iki konuşmayı yan yana okuyup "hangisiyle konuşmayı tercih ederdin?" diye seçer.)

#### Human evaluation metrics (See et al., 2019)

- **Avoiding repetitions** — tekrar etmemek
- **Interestingness** — ilginçlik
- **Making sense** — anlamlı olmak
- **Fluency** — akıcılık
- **Listening** — karşıdakini dinlemek (söylediğine uygun cevap)
- **Inquisitiveness** — soru sorma, merak
- **Humanness** — insana benzerlik
- **Engagingness** — konuşmayı sürdürme isteği uyandırmak

![See et al. (2019): düşük seviyeli kontrol edilebilir özellikler (repetition, specificity, response-relatedness, question-asking) → konuşma yönlerinin insan değerlendirmesi (avoiding repetition, interestingness, making sense, fluency, listening, inquisitiveness) → genel kalite (humanness, engagingness).](../../../NLP/fig/nlpB_paper_see2019_fig1.png)

> Figür: See et al. (2019), *What makes a good conversation? How controllable attributes affect human judgments*, Figure 1 — [arXiv:1902.08654](https://arxiv.org/abs/1902.08654)

- Figürdeki fikir: soldaki düşük seviyeli özellikleri (ör. n-gram tekrarını) kontrol ederek ortadaki konuşma yönlerini, onlar üzerinden de sağdaki **humanness** ve **engagingness**'i etkileyebiliyorsun. Paper'ın ilginç bulgusu: humanness ve engagingness aynı şey değil — insan gibi olmadan da ilgi çekici olunabiliyor.

- Otomatik bir proxy örneği: Google'ın **Meena** chatbot'unda (Adiwardana et al., 2020) insanlar her cevabı **sensibleness** (mantıklı mı) ve **specificity** (bağlama özgü mü, yoksa "I don't know" gibi genel mi) açısından etiketledi; ortalamasına **SSA (Sensibleness and Specificity Average)** dendi. SSA'nın modelin **perplexity**'si ile güçlü korelasyonu var:

![Meena: interactive SSA ile perplexity arasında güçlü negatif korelasyon; insanlar %86, Meena %79, XiaoIce %31 SSA.](../../../NLP/fig/nlpB_paper_adiwardana2020_fig1.png)

> Figür: Adiwardana et al. (2020), *Towards a Human-like Open-Domain Chatbot*, Figure 1 — [arXiv:2001.09977](https://arxiv.org/abs/2001.09977)

- Figürde her nokta Meena'nın farklı bir versiyonu: perplexity düştükçe SSA artıyor. Yatay çizgiler diğer sistemler ve insanlar (Human %86). Yani open-domain chatbot'larda daha iyi bir LM (düşük perplexity) genelde daha iyi insan değerlendirmesi demek.

#### More fine-grained evaluation

- **User satisfaction survey**'leri — örnek: Walker et al. (2000), PARADISE çerçevesi. Kullanıcıya konuşmadan sonra şu tarz sorular (Likert ölçeği) sorulur:
    - TTS performance: "Was the system easy to understand?"
    - ASR performance: "Did the system understand what you said?"
    - Task ease: "Was it easy to find the message/flight/train you wanted?"
    - Interaction pace: "Was the pace of interaction with the system appropriate?"
    - User expertise: "Did you know what you could say at each point?"
    - System response: "How often was the system sluggish and slow to reply to you?"
    - Expected behavior: "Did the system work the way you expected it to?"
    - Future use: "Do you think you'd use the system in the future?"

#### Other metrics (efficiency / quality cost)

- Dialogue'un **toplam süresi** (saniye).
- **Toplam turn** sayısı.
- **Toplam sorgu (query)** sayısı.
- Kullanıcının **barge-in yapmak zorunda kaldığı** sayısı.
- ... (ör. ASR reject prompt sayısı, kullanıcının yardım istediği sayı)

### Designing dialogue systems

#### User-centered design

- Chatbot'larda **kullanıcılar çok önemli** bir rol oynar.
- **HCI (Human-Computer Interaction)** alanıyla yakından ilişkili (Gould & Lewis, 1985).
- Üç ilke:
    1. **Kullanıcıyı ve görevi incele** (study the user and the task) — **value-sensitive design**: paydaşların değerlerini tasarımın başından hesaba kat.
    2. **Simülasyon kur** — **Wizard of Oz study**: kullanıcı bir sistemle konuştuğunu sanır ama aslında perde arkasında bir **insan** ("wizard") cevap verir. Bunu şöyle düşün: *Oz Büyücüsü*'ndeki büyücünün aslında perdenin arkasındaki sıradan bir adam olması gibi. Böylece sistem daha yazılmadan kullanıcıların nasıl konuştuğu öğrenilir ve veri toplanır (MultiWOZ veri seti adını buradan alır).
    3. **Tasarımı kullanıcılar üzerinde iteratif olarak test et.**

#### Ethical design

- Yapay agent'ların tasarımının **kritik** bir parçası.
- **Mary Shelley'nin Frankenstein'ı:** etik ve insani kaygıları düşünmeden agent yaratmanın klasik metaforu.
- **Etik sorunlar:**
    - **Safety:** kullanıcıları istismar eden, sürücülerin dikkatini dağıtan ya da kötü tıbbi tavsiye veren sistemler.
    - **Representational harm:** belirli sosyal grupları aşağılayan sistemler.
    - **Privacy:** bilgi sızıntısı (information leakage).

#### Safety

- **Mental health chatbot'ları:**
    - **Yanlış şeyi söylememek** son derece önemli (ör. kriz anındaki bir kullanıcıya).
- **Araç içi (in-vehicle) conversational agent'lar:**
    - Ortamın ve sürücünün **dikkat seviyesinin** farkında olmalı (ör. zor bir trafik anında konuşmayı ertelemek).

#### Microsoft Tay

- Bunu hatırlayan var mı acaba?
- Twitter'da kullanıcılarla etkileşerek öğrenen bir chatbot'tu. Hemen **saldırgan ve küfürbaz** hâle geldi:
    - Müstehcen ve kışkırtıcı tweet'ler,
    - Nazi propagandası, komplo teorileri,
    - Kadınları online taciz etmeye başladı,
    - Twitter kullanıcılarının **ırkçılığını ve kadın düşmanlığını yansıttı**.
- Microsoft onu **16 saat içinde** kapattı!
- Bu **2016**'daydı (Mart 2016).
- Ders: kullanıcı girdisinden **online öğrenen** bir sistem, kötü niyetli kullanıcılar tarafından kolayca "zehirlenebilir" (garbage-in, garbage-out'un en uç örneği).

#### For the 500th time — bias in datasets

- Tay'in gösterdiği türden istismar, dialogue sistemlerini eğitmek için kullanılan **veri setlerinde zaten vardı**.
- **Henderson et al. (2018)**, dialogue sistemlerinin standart training veri setlerinde (Twitter, Reddit, ...) **hate-speech ve bias detector'ları** çalıştırdı.
- Bias ve hate-speech buldular:
    - **Training data'nın içinde**,
    - **O veriyle eğitilmiş dialogue modellerinde.**
- Çözüm yönlerinden biri: veri setlerini **data statement**'larla belgelemek (Bender & Friedman, 2018) — veri kimden, hangi dilden/lehçeden, hangi bağlamda toplandı.

#### For the 501st time! Privacy

- **Kullanıcı verisiyle eğitim** yapmak.
- **Kazara bilgi sızıntısı (accidental information leakage):**
    - Henderson et al. (2018), simülasyonda sızıntının **olabileceğini** gösterdi: training verisine gömülü gizli bilgiler (ör. şifre benzeri anahtar-değer çiftleri), doğru tetikleyici girdiyle modelden geri çekilebiliyor.
- **Kasıtlı bilgi sızıntısı (intentional information leakage):**
    - Kullanıcı verisini **geliştiriciye ya da reklamcılara göndermek** üzere tasarlanmış dialogue sistemleri.
    - **Privacy-preserving** dialogue sistemlerini düşünmek önemli — **privacy-by-design** (ör. Almond: Campagna et al., 2017 — açık, crowdsourced, privacy-preserving sanal asistan mimarisi).

### Learning goals (Week 13) — revisited

1. **Conversational agent'ları tanımla** → chatbot'lar (sohbet) vs task-based agent'lar (frame/slot ile görev).
2. **Mimarileri açıkla** → rule-based (ELIZA, PARRY), corpus-based (retrieval / generation / hybrid), GUS frame-based ve dialogue-state (NLU → DST → policy → NLG).
3. **Slot-filling uygula** → regex kuralları ya da BIO tagging + encoder; frame'deki boş slot'lar için soru sor.
4. **Değerlendir** → task success, slot error rate, insan değerlendirmesi (See et al. metrikleri, SSA), user satisfaction survey'leri, efficiency metrikleri.
5. **Etik tasarla** → user-centered design, Wizard of Oz, safety, representational harm, privacy; Tay dersi.

- Sonraki ders (son ders): "NLP in other fields" — seçilmiş sunumlar serisi.

### Sık yapılan hatalar / sınav tuzakları

- **Chatbot ≠ task-based agent.** Chatbot açık uçlu sohbet içindir; task-based agent **frame/slot** ile tek bir görevi tamamlar.
- ELIZA'nın **dünya bilgisi yok**; sadece pattern-transform kuralları ve zamir çevirisi (reflection) var. PARRY'yi ELIZA'dan ayıran **mental state / affect variables** (fear, anger, mistrust).
- PARRY Turing testinin **tam hâlini değil**, sadece **text tabanlı, sınırlı bir versiyonunu** geçti.
- **Response by retrieval** cevabı **üretmez**, corpus'tan **seçer**; **response by generation** token token üretir.
- **Classic IR** = TF-IDF + cosine; **neural IR** = iki encoder (bi-encoder) + **dot product**.
- Slot filling'de **BIO** tag'leri NER'dekiyle aynı mantık; domain+intent genelde son `<EOS>` token'ına verilir.
- **Slot error rate'in paydası referans slot sayısıdır** (sistemin bulduğu slot sayısı değil). Insertion'lar da hataya dahil — bu yüzden SER 1'i geçebilir.
- **Task success** ile **slot error rate** farklı şeyler: SER 1/3 olabilir ama task yine de başarısız (yanlış saatte toplantı).
- **Delexicalization** training'de slot değerlerini placeholder ile değiştirmek; **relexicalization** üretim sonrası geri doldurmak.
- `confreq` gibi dialogue act'ler **grounding + speech act**'i birlikte taşır.
- **Barge-in** = kullanıcının sistemin sözünü kesebilmesi; **end-pointing** = kullanıcının konuşmayı bitirdiğini tespit etmek. Karıştırma.
- Grounding'deki **principle of closure** Clark (**1996**) ve Norman (1988)'e dayanır.

### Endüstride

- **Task-based asistanlar:** Alexa, Siri, Google Assistant hâlâ domain → intent → slot pipeline'ını kullanıyor; açık kaynakta **Rasa** (NLU + dialogue policy), Google **Dialogflow**, Amazon **Lex** aynı frame/slot fikri üzerine kurulu ("intents", "entities/slots", "fulfillment").
- **LLM tabanlı asistanlar:** slot filling yerine **function calling / tool use**: LLM, JSON şemasına uyan bir "frame" doldurur (`book_flight(origin=..., dest=..., date=...)`), eksik argüman varsa kullanıcıya sorar — GUS'un modern hâli.
- **Retrieval:** müşteri destek botlarında cevap retrieval + **RAG** (LLM'in cevabını retrieval ile bulunan dokümanlara dayandırması); embedding için sentence-transformers, indeks için FAISS / vektör veritabanları.
- **Değerlendirme:** LLM-as-a-judge, Chatbot Arena tarzı **pairwise human preference** (ACUTE-Eval'ın torunu), task-based için end-to-end task success; üretimde turn sayısı, escalation (insana devretme) oranı, CSAT anketleri.
- **Safety:** prompt injection, jailbreak, toxicity filtreleri, PII redaction; sağlık/finans gibi alanlarda guardrail'ler ve insan devri zorunlu.

### Pratik

- **Soru:** Aşağıdaki frame için kullanıcı "I'd like to fly from Boston to Denver next Friday" diyor. Hangi slot'lar dolar, sistem sonra ne sormalı?
    - Frame: ORIGIN, DEST, DEP DATE, DEP TIME, AIRLINE.
    - **Cevap:** ORIGIN = Boston, DEST = Denver, DEP DATE = next Friday (somut tarihe normalize edilir). Boş kalanlar DEP TIME ve AIRLINE → sistem "What time would you like to leave?" diye sorar (sonra airline).
- **Soru:** "Show me morning flights from Boston to SF on Tuesday" cümlesini BIO tag'leriyle etiketle.
    - **Cevap:** Show/O me/O morning/B-DEPTIME flights/O from/O Boston/B-ORIGIN to/O SF/B-DEST on/O Tuesday/B-DEPDATE; `<EOS>` → AIR-TRAVEL + SHOW-FLIGHTS.
- **Soru:** Referans: {PERSON: Chris, TIME: 10:30, ROOM: Gates 104}. Sistem: {PERSON: Kris, TIME: 10:30}. Slot error rate kaç?
    - **Cevap:** Kris ≠ Chris → 1 substitution; ROOM yok → 1 deletion. SER = 2/3.
- **Soru:** ELIZA'nın (0 YOU 0 ME) → (WHAT MAKES YOU THINK I 3 YOU) kuralı "You really like me" cümlesine ne cevap verir?
    - **Cevap:** Parçalar: (1) boş, (2) YOU, (3) really like, (4) ME → "WHAT MAKES YOU THINK I REALLY LIKE YOU".
- **Soru:** Retrieval-based ve generation-based chatbot'un birer avantaj ve dezavantajını söyle.
    - **Cevap:** Retrieval: cevaplar insan yazımı, akıcı ve kontrol edilebilir / ama corpus'ta olmayan bir duruma cevap veremez. Generation: her duruma özgün cevap üretebilir / ama tekrarcı, generic ya da halüsinasyonlu cevaplar üretebilir.
- **Soru:** "Okay, what's next?" ile "What's next?" arasındaki fark hangi kavramla açıklanır?
    - **Cevap:** **Grounding** — "Okay", kullanıcının cevabının alındığını gösteren bir acknowledgment.
- **Soru:** Microsoft Tay neden 16 saatte kapatıldı; bundan hangi tasarım dersleri çıkar?
    - **Cevap:** Kullanıcılardan online öğrendi ve kötü niyetli kullanıcılar onu ırkçı/kadın düşmanı içerik üretmeye yönlendirdi. Ders: training verisini ve kullanıcı girdisini filtrele, online öğrenmeyi kısıtla, safety testleri ve red-teaming yap, privacy-by-design uygula.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 26 "Conversation and its Structure" ve Appendix K "Frame-based Dialogue Systems". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/), [K.pdf](https://web.stanford.edu/~jurafsky/slp3/K.pdf), [26.pdf](https://web.stanford.edu/~jurafsky/slp3/26.pdf)
- Weizenbaum, J. (1966). ELIZA — A Computer Program for the Study of Natural Language Communication Between Man and Machine. *Communications of the ACM*, 9(1), 36–45. [doi:10.1145/365153.365168](https://doi.org/10.1145/365153.365168)
- Colby, K. M., Weber, S., & Hilf, F. D. (1971). Artificial Paranoia. *Artificial Intelligence*, 2(1), 1–25. [doi:10.1016/0004-3702(71)90002-6](https://doi.org/10.1016/0004-3702(71)90002-6)
- Colby, K. M., Hilf, F. D., Weber, S., & Kraemer, H. C. (1972). Turing-like indistinguishability tests for the validation of a computer simulation of paranoid processes. *Artificial Intelligence*, 3, 199–221. [doi:10.1016/0004-3702(72)90049-5](https://doi.org/10.1016/0004-3702(72)90049-5)
- Bobrow, D. G., Kaplan, R. M., Kay, M., Norman, D. A., Thompson, H., & Winograd, T. (1977). GUS, a frame-driven dialog system. *Artificial Intelligence*, 8(2), 155–173. [doi:10.1016/0004-3702(77)90018-2](https://doi.org/10.1016/0004-3702(77)90018-2)
- Sacks, H., Schegloff, E. A., & Jefferson, G. (1974). A simplest systematics for the organization of turn-taking for conversation. *Language*, 50(4), 696–735. [doi:10.2307/412243](https://doi.org/10.2307/412243)
- Austin, J. L. (1962). *How to Do Things with Words*. Oxford: Clarendon Press. — Wittgenstein, L. (1953). *Philosophical Investigations*. Oxford: Blackwell. — Bach, K. & Harnish, R. M. (1979). *Linguistic Communication and Speech Acts*. MIT Press.
- Clark, H. H. (1996). *Using Language*. Cambridge University Press. — Clark, H. H. & Schaefer, E. F. (1989). Contributing to Discourse. *Cognitive Science*, 13(2), 259–294. [doi:10.1207/s15516709cog1302_7](https://doi.org/10.1207/s15516709cog1302_7) — Norman, D. A. (1988). *The Design of Everyday Things*. Basic Books.
- Cohen, M. H., Giangola, J. P., & Balogh, J. (2004). *Voice User Interface Design*. Addison-Wesley.
- Young, S., Gašić, M., Keizer, S., Mairesse, F., Schatzmann, J., Thomson, B., & Yu, K. (2010). The Hidden Information State model: A practical framework for POMDP-based spoken dialogue management. *Computer Speech & Language*, 24(2), 150–174. [doi:10.1016/j.csl.2009.04.001](https://doi.org/10.1016/j.csl.2009.04.001)
- Williams, J. D., Raux, A., & Henderson, M. (2016). The Dialog State Tracking Challenge Series: A Review. *Dialogue & Discourse*, 7(3), 4–33. [doi:10.5087/dad.2016.301](https://doi.org/10.5087/dad.2016.301)
- Mrkšić, N., Ó Séaghdha, D., Wen, T.-H., Thomson, B., & Young, S. (2017). Neural Belief Tracker: Data-Driven Dialogue State Tracking. ACL. [arXiv:1606.03777](https://arxiv.org/abs/1606.03777)
- Budzianowski, P. et al. (2018). MultiWOZ — A Large-Scale Multi-Domain Wizard-of-Oz Dataset for Task-Oriented Dialogue Modelling. EMNLP. [arXiv:1810.00278](https://arxiv.org/abs/1810.00278)
- Zhou, L., Gao, J., Li, D., & Shum, H.-Y. (2020). The Design and Implementation of XiaoIce, an Empathetic Social Chatbot. *Computational Linguistics*, 46(1). [arXiv:1812.08989](https://arxiv.org/abs/1812.08989)
- Roller, S. et al. (2021). Recipes for building an open-domain chatbot. EACL. [arXiv:2004.13637](https://arxiv.org/abs/2004.13637)
- Humeau, S., Shuster, K., Lachaux, M.-A., & Weston, J. (2020). Poly-encoders: Transformer Architectures and Pre-training Strategies for Fast and Accurate Multi-sentence Scoring. ICLR. [arXiv:1905.01969](https://arxiv.org/abs/1905.01969)
- Adiwardana, D. et al. (2020). Towards a Human-like Open-Domain Chatbot. [arXiv:2001.09977](https://arxiv.org/abs/2001.09977)
- Paranjape, A., See, A. et al. (2020). Neural Generation Meets Real People: Towards Emotionally Engaging Mixed-Initiative Conversations (Chirpy Cardinal). Alexa Prize Proceedings. [arXiv:2008.12348](https://arxiv.org/abs/2008.12348)
- Rashkin, H., Smith, E. M., Li, M., & Boureau, Y.-L. (2019). Towards Empathetic Open-domain Conversation Models: a New Benchmark and Dataset. ACL. [arXiv:1811.00207](https://arxiv.org/abs/1811.00207)
- Li, J., Monroe, W., Ritter, A., Galley, M., Gao, J., & Jurafsky, D. (2016). Deep Reinforcement Learning for Dialogue Generation. EMNLP. [arXiv:1606.01541](https://arxiv.org/abs/1606.01541)
- See, A., Roller, S., Kiela, D., & Weston, J. (2019). What makes a good conversation? How controllable attributes affect human judgments. NAACL. [arXiv:1902.08654](https://arxiv.org/abs/1902.08654)
- Walker, M. A., Kamm, C. A., & Litman, D. J. (2000). Towards developing general models of usability with PARADISE. *Natural Language Engineering*, 6(3–4), 363–377. [doi:10.1017/S1351324900002503](https://doi.org/10.1017/S1351324900002503)
- Gould, J. D. & Lewis, C. (1985). Designing for usability: key principles and what designers think. *Communications of the ACM*, 28(3), 300–311. [doi:10.1145/3166.3170](https://doi.org/10.1145/3166.3170)
- Henderson, P., Sinha, K., Angelard-Gontier, N., Ke, N. R., Fried, G., Lowe, R., & Pineau, J. (2018). Ethical Challenges in Data-Driven Dialogue Systems. AIES '18. [arXiv:1711.09050](https://arxiv.org/abs/1711.09050)
- Campagna, G., Ramesh, R., Xu, S., Fischer, M., & Lam, M. S. (2017). Almond: The architecture of an open, crowdsourced, privacy-preserving, programmable virtual assistant. WWW '17, 341–350. [doi:10.1145/3038912.3052562](https://doi.org/10.1145/3038912.3052562)
- Bender, E. M. & Friedman, B. (2018). Data Statements for Natural Language Processing: Toward Mitigating System Bias and Enabling Better Science. *TACL*, 6, 587–604. [doi:10.1162/tacl_a_00041](https://doi.org/10.1162/tacl_a_00041)
- Kod kaynakları: [NLTK `nltk.chat.eliza`](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/chat/eliza.py), [sentence-transformers semantic search örneği](https://github.com/UKPLab/sentence-transformers/blob/49295cdf06485b4e1199c02baea486da506effa2/examples/sentence_transformer/applications/semantic-search/semantic_search.py), [Hugging Face Transformers — Chat basics](https://huggingface.co/docs/transformers/conversations)
