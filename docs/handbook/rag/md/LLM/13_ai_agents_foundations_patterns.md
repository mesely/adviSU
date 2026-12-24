---
course: LLM
course_title: "Large Language Models (CS 455/555)"
title: "Ünite 13 — AI Agents I–II: Temeller, Tool Use, ReAct ve İleri Kalıplar"
language: tr
source: LLM/13_ai_agents_foundations_patterns.md
covers:
  - "Agent tanımı: LLM = reasoning core + perception, action, iteration; stateless fonksiyondan aktöre geçiş"
  - "Klasik ajan taksonomisi ve otonomi spektrumu (L0–L3); agent anatomisi (Thought, Action, Observation, Response)"
  - "Tool use / function calling: LLM–host–tool sorumluluk ayrımı, güvenlik katmanları, indirect prompt injection"
  - "ReAct döngüsünü sıfırdan kurmak (Anthropic Messages API ile 3 adımlı dans)"
  - "Module 2: Plan-and-Execute, model cascading, re-planning; multi-agent (supervisor vs swarm), CrewAI vs LangGraph; Agentic RAG"
sections:
  - {line: 41, title: "13.1 Agent kavramı ve temelleri"}
  - {line: 66, title: "13.2 Agent anatomisi ve bileşenler"}
  - {line: 78, title: "13.3 Tool use ve function calling mekanizması"}
  - {line: 92, title: "13.4 ReAct (Reasoning + Acting) paradigması"}
  - {line: 103, title: "13.5 Agent uygulamaları: koda dönüştürme (kompakt notlar)"}
  - {line: 218, title: "13.6 Design reasoning ve failure analysis (Module 1, sınav hazırlığı)"}
  - {line: 226, title: "13.7 Module 2 — Planning ve task decomposition (Plan-and-Execute)"}
  - {line: 253, title: "13.8 Multi-agent sistemler"}
  - {line: 345, title: "13.9 Agentic RAG"}
  - {line: 380, title: "13.10 Design reasoning ve failure analysis (Module 2, sınav hazırlığı)"}
  - {line: 388, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 398, title: "Endüstride"}
  - {line: 405, title: "Kaynaklar"}
---

## Ünite 13 — AI Agents I–II: Temeller, Tool Use, ReAct ve İleri Kalıplar

**Bu bölümde:**

- Agent tanımı: LLM = reasoning core + perception, action, iteration; stateless fonksiyondan aktöre geçiş
- Klasik ajan taksonomisi ve otonomi spektrumu (L0–L3); agent anatomisi (Thought, Action, Observation, Response)
- Tool use / function calling: LLM–host–tool sorumluluk ayrımı, güvenlik katmanları, indirect prompt injection
- ReAct döngüsünü sıfırdan kurmak (Anthropic Messages API ile 3 adımlı dans)
- Module 2: Plan-and-Execute, model cascading, re-planning; multi-agent (supervisor vs swarm), CrewAI vs LangGraph; Agentic RAG

Bu ünite dersin *AI Agents I: Foundations (Module 1)* ve *AI Agents II: Advanced Patterns (Module 2)* notlarıdır. Module 3 (MCP, agent evaluation, production) ve Araya Pratik 12 bir sonraki ünitededir (Ünite 14).

### 13.1 Agent kavramı ve temelleri

- **Tanım:** LLM tabanlı bir **agent**; bir LLM'i **akıl yürütme çekirdeği (reasoning core)** olarak kullanan ve onu **Perception** (algılama), **Action** (eylem) ve **Iteration** (tekrarlı döngü) yetenekleriyle genişleten bir sistemdir.
- **Stateless fonksiyondan aktöre geçiş:** Saf LLM'ler (RAG dahil) sadece **"okuma"** yapabilen kütüphaneciler gibidir; agent'lar ise dış dünyaya etki edebilen (**side effects**), telefon ve takvim kullanabilen kütüphanecilerdir.
  - Bunu şöyle düşün: RAG'daki kütüphaneci sana doğru kitabı bulup okur; agent kütüphaneci ise kitabı okuduktan sonra yazara e-posta atar, toplantı ayarlar — yani dünyayı değiştirir. Risk de buradan doğar.

#### Klasik ajan taksonomisi (Russell & Norvig)

| Tür | Nasıl çalışır | Örnek |
|---|---|---|
| **Simple reflex** | Kurallara (condition–action) göre, sadece anlık algıya bakarak | Termostat |
| **Model-based reflex** | Dünya hakkında içsel bir **durum (state)** tutar | Görmediği şeyi hatırlayan robot süpürge |
| **Goal-based** | Hedefe giden aksiyonları **planlar** | A* ile rota bulan navigasyon |
| **Utility-based** | **Fayda fonksiyonunu** maksimize eder (hedefler arası takas) | En hızlı + en ucuz rotayı tartan navigasyon |
| **Learning** | Deneyimlerinden **politikasını** iyileştirir | RL ajanı |

#### Otonomi spektrumu

| Seviye | Ad | Kontrol kimde |
|---|---|---|
| **L0** | Chatbot | Tek seferlik soru–cevap |
| **L1** | Tool use | Turn başına **bir** araç çağrısı; kontrol kullanıcıda |
| **L2** | ReAct loop | Çok adımlı akıl yürütme; **döngü modelin kontrolünde** |
| **L3** | Autonomous | Uzun vadeli planlama, kendi hedeflerini yönetme |

### 13.2 Agent anatomisi ve bileşenler

- **Thought (düşünce):** Modelin **neden** bir aksiyon alacağına dair ürettiği ara akıl yürütme adımları (Chain-of-Thought, Ünite 8).
- **Action (aksiyon):** Dış dünyaya yapılan **yapılandırılmış çağrı** (tool call: isim + argümanlar).
- **Observation (gözlem):** Aracın döndürdüğü verinin tekrar **context window**'a beslenmesi.
- **Response (yanıt):** Döngüyü sonlandıran, kullanıcıya yönelik final mesajı.
- **Tools & Memory:** Sistemin **beceri setini** (tools) ve kısa/uzun vadeli **bilgisini** (memory: konuşma geçmişi, vektör DB, notlar) temsil eder.

```text
Goal → [Thought → Action → Observation] × n → Response
```

### 13.3 Tool use ve function calling mekanizması

- **Yanlış bilinen:** LLM'ler **asla** kodu bizzat çalıştırmaz veya API çağırmaz. Sadece host programın (senin Python kodun veya API sağlayıcısı) bunu yapması için **yapılandırılmış bir istek (structured request)** oluşturur.
- **Sorumluluk ayrımı:**

| Bileşen | Sorumluluk |
|---|---|
| **LLM** | **Hangi** aracın yararlı olacağına ve argümanlara karar verir |
| **Host** | İsteği **kontrol eder, çalıştırır** ve güvenliği sağlar |
| **Tool** | Gerçek dış aksiyonu gerçekleştirir |

- **Güvenlik katmanları:** Tool calling'in host tarafından yönetilmesi; eylemlerin **reddedilmesini**, **onaylanmasını** (Human-in-the-loop) veya **izole edilmesini** (sandboxing) mümkün kılar.
- **Indirect prompt injection riski:** Aracın getirdiği veride (ör. bir web sayfası, e-posta, PDF) gizli talimatlar varsa agent bu veriyi talimat sanıp "kullanıcının dosyalarını sil" gibi eylemler yapabilir (Greshake et al., 2023). **Çözüm:** Getirilen içeriği her zaman **"veri" (untrusted data)** olarak işlemek, **"sistem talimatı"** olarak değil; yan etkili araçları onaya bağlamak (Ünite 14).

### 13.4 ReAct (Reasoning + Acting) paradigması

- **Mantık:** Akıl yürütme (Thought) ve eylem (Action) adımlarının **iç içe geçtiği (interleaved)** bir döngüdür. Model her adımdan sonra ne gördüğünü (Observation) değerlendirir ve bir sonraki adıma karar verir (Yao et al., 2022).
- **Çözdüğü problem:** Modelin sadece bir araç çağırıp durması (**one-shot tool use**) yerine, eksik bilgileri fark edip döngüyü kendi başına tamamlamasını sağlar. CoT tek başına halüsinasyona açıkken (dış dünyaya bakmaz), sadece Action ise plansızdır; ReAct ikisini birleştirir.

ReAct paper'ının Figure 1'i bu karşılaştırmayı aynı HotpotQA sorusunda yapar: (1a) standart prompt doğrudan yanlış cevap veriyor; (1b) CoT kendi kafasından "Apple TV" diye halüsinasyon görüyor (kırmızı); (1c) Act-Only arama yapıyor ama ne bulduğunu yorumlayamayıp "yes" ile bitiriyor; (1d) ReAct her Thought'ta gözlemi değerlendirip aramayı "Front Row (software)" olarak düzeltiyor ve doğru cevaba (keyboard function keys) ulaşıyor. Alt yarıda aynı fark AlfWorld ev görevinde: Act-Only aynı başarısız eylemi tekrarlıyor, ReAct `Think` adımlarıyla planlıyor.

![ReAct Figure 1: (üst) HotpotQA sorusunda Standard, CoT (Reason Only), Act-Only ve ReAct (Reason + Act) karşılaştırması; (alt) AlfWorld görevinde Act-Only vs ReAct. Kırmızı: hatalı adımlar, yeşil: doğru bilgi.](../../../LLM/fig/paper_yao2022_fig1.png)

> Figür: Yao et al. (2022; ICLR 2023), *ReAct: Synergizing Reasoning and Acting in Language Models*, Figure 1 — [arXiv:2210.03629](https://arxiv.org/abs/2210.03629)

### 13.5 Agent uygulamaları: koda dönüştürme (kompakt notlar)

**1. Mock/stub tool (eğitim amaçlı).** İnternet veya API anahtarı gerektirmeden döngüyü test etmek için kullanılır:

```python
def search_papers_mock(query: str, limit: int = 3):
    # Gerçek dünya yerine statik, öngörülebilir veri döndürür
    return [{"pid": "p1", "title": "Mock Paper", "year": 2025}][:limit]
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (notumdan; `pid` alanı aşağıdaki toy agent ile uyumlu olsun diye eklendi).

**2. Local toy agent (deterministik döngü).** LLM yerine kural tabanlı bir mantıkla çalışan ajan yapısı — döngünün iskeletini LLM'siz anlamak için:

```python
def choose_action(question, memory):
    if not memory:  # İlk adım: arama yap
        return "search_papers", {"query": question}
    # Sonraki adımlar: arama sonuçlarını incele, okunmamış varsa oku
    read = {m["pid"] for m in memory if m.get("action") == "read_paper"}
    hits = next(m["result"] for m in memory if m.get("action") == "search_papers")
    unread = [hit["pid"] for hit in hits if hit["pid"] not in read]
    if unread:
        return "read_paper", {"pid": unread[0]}
    return None  # Bitti -> final cevap
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (notumdaki sözde kod — `not_read_yet` — çalışır hâle getirildi).

**3. Function calling (Anthropic/OpenAI tarzı): 3 adımlı dans.** (1) aracı JSON Schema ile **deklare et**, (2) modelden **aksiyon isteği** (`tool_use`) al, (3) host tarafında **çalıştır** ve sonucu `tool_result` olarak **geri besle (reinjection)**:

```python
client = anthropic.Anthropic()

tools = [
    {
        "name": "get_weather",
        "description": "Get the current weather for a given location.",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City and state, e.g. San Francisco, CA",
                }
            },
            "required": ["location"],
        },
    }
]
messages = [{"role": "user", "content": "What's the weather in San Francisco?"}]

# Claude replies with a tool_use block naming the tool and its arguments.
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    tools=tools,
    # Ask for at most one tool call in each turn.
    tool_choice={"type": "auto", "disable_parallel_tool_use": True},
    messages=messages,
)
tool_use = next(block for block in response.content if block.type == "tool_use")
print(f"Claude called {tool_use.name} with {json.dumps(tool_use.input)}")

# Run the tool, then send the result back in a tool_result block.
weather = "15 degrees Celsius, partly cloudy"  # your weather lookup goes here
messages += [
    {"role": "assistant", "content": response.content},
    {
        "role": "user",
        "content": [
            {"type": "tool_result", "tool_use_id": tool_use.id, "content": weather}
        ],
    },
]
followup = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    tools=tools,
    tool_choice={"type": "auto", "disable_parallel_tool_use": True},
    messages=messages,
)

# Claude uses the result to answer the original question.
final_text = next(block for block in followup.content if block.type == "text")
print(final_text.text)
```

> Kaynak: [Claude API Docs — Tool use overview](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview) — Python örneği, "round trip in full for a client tool". Dikkat edilecek üç nokta: `description` modelin aracı seçmesini sağlayan prompt'tur; modelin `tool_use` cevabı **assistant mesajı olarak** geçmişe eklenir; sonuç `tool_use_id` ile eşleştirilir.

**4. ReAct döngüsünü manuel kurmak (from scratch).** Kütüphane kullanmadan ajanı yöneten ana döngü:

```python
def run_agent(question, max_iters=5):
    messages = [{"role": "user", "content": question}]
    for _ in range(max_iters):
        r = client.messages.create(model=MODEL, max_tokens=1024,
                                   tools=TOOLS, messages=messages)
        if r.stop_reason != "tool_use":  # Model final cevabı verdi mi?
            return "".join(b.text for b in r.content if b.type == "text")
        # Modelin tool_use cevabını geçmişe ekle
        messages.append({"role": "assistant", "content": r.content})
        # Model araç istediyse araçları çalıştır, sonuçları tek user mesajında döndür
        results = []
        for block in r.content:
            if block.type == "tool_use":
                obs = TOOL_IMPLS[block.name](**block.input)
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": str(obs)})
        messages.append({"role": "user", "content": results})
    return "Max iterations reached"  # Cost runaway koruması
```

> Not: bu örnek, yukarıdaki Claude API doküman örneğinden uyarlanmıştır (notumdaki sürümde `r.content.text`, eksik assistant mesajı ve `"id"` anahtarı düzeltildi).

### 13.6 Design reasoning ve failure analysis (Module 1, sınav hazırlığı)

- **Neden `max_iters` koyuyoruz?** Agent'ın aynı hatayı tekrar ettiği veya çıkmaz sokağa girdiği durumlarda **infinite loop** oluşup maliyetin patlamasını (**cost runaway**) engellemek için.
- **Tool design prensibi:** Araç isimleri ve açıklamaları aslında **prompt'un bir parçasıdır**. Açıklama belirsizse model yanlış aracı seçer. Hata mesajları da **açıklayıcı** olmalıdır (ör. `"Error: gpa kolonu yok, mevcutlar: name, cgpa"`) ki model kendi hatasını düzeltebilsin (**self-correction**).
- **Analiz:** Sınavda "Ajana bir soru sorduk, arama yaptı ama sonucun içinde veri olmasına rağmen 'bilmiyorum' dedi" senaryosu verilirse: neden, modelin **Observation**'ı doğru değerlendirememesi (ör. sonuç bağlama hiç eklenmemiş, yanlış `tool_use_id`, çok uzun/gürültülü gözlem) veya döngüde **Thought** adımını atlayıp direkt cevaba odaklanması olabilir.

**PhD TA tavsiyesi:** Sınavda bir kod bloğu verildiğinde modelin `stop_reason`'ına bakmayı unutma. `tool_use` gelmişse ajan hâlâ döngüdedir, eylem bekliyordur. `end_turn` (veya araç bloğu içermeyen içerik) gelmişse model döngüyü bitirmeye çalışıyordur. (`max_tokens` gelmişse cevap yarıda kesilmiştir — bitmiş sanma.)

### 13.7 Module 2 — Planning ve task decomposition (Plan-and-Execute)

- **ReAct'in limitleri:** ReAct döngüsü yaklaşık **5–10 araç çağrısından** sonra ana hedeften sapabilir (**goal drift**) veya context window ara gözlemlerle dolduğu için hata yapmaya başlar.
- **Plan-and-Execute:** Karmaşık görevleri önce bir **Planner** ile alt görevlere böler, ardından bir **Executor** ile bunları sırayla çalıştırır; sonda bir **Synthesizer** sonuçları birleştirir (Plan-and-Solve fikri; Wang et al., 2023).
  - Fikrin kaynağı olan Plan-and-Solve prompting'de bu ayrım tek bir prompt içinde yapılır: (a) "Let's think step by step" ile model ara adımda yanlış çıkarım yapıp %55 buluyor; (b) "önce problemi anla ve bir **plan** çıkar, sonra planı adım adım **uygula**" denince model önce 3 adımlık planı yazıyor, sonra her adımı sırayla çözüp doğru cevabı (%60) buluyor; (c) cevap ayrı bir çıkarma prompt'uyla okunuyor. Plan-and-Execute ajanı bu planlama/yürütme ayrımını ayrı LLM çağrılarına (Planner / Executor) bölmüş hâlidir.

![Plan-and-Solve: (a) Zero-shot-CoT yanlış akıl yürütme, (b) PS prompting ile önce plan (Step 1–3) sonra çözüm, (c) cevap çıkarma prompt'u.](../../../LLM/fig/paper_wang2023_fig2.png)

> Figür: Wang et al. (2023), *Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models*, Figure 2 — [arXiv:2305.04091](https://arxiv.org/abs/2305.04091)

- **Model cascading:** Planlama bilişsel olarak zordur → Planner için **en güçlü** model (ör. GPT-4o); yürütme mekaniktir → Executor için **daha ucuz/hızlı** model.
- **Re-planning:** Bir adım başarısız olursa ajan **tüm planı çöpe atmaz**; sadece kalan adımları günceller veya hatayı düzeltmek için yeni bir adım ekler.

```python
# Strong model plans, cheap model executes
def execute_plan(goal):
    tasks = planner.plan(goal)  # Returns list of {"step": "search", "query": "..."}
    results = []
    for task in tasks:
        # Executor call
        res = executor.run_tool(task["step"], task["query"])
        results.append(res)
    return synthesizer.summarize(goal, results)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (şematik; re-planning için döngü içinde `if res.failed: tasks = planner.replan(goal, results, tasks)` gibi bir dal eklenir).

### 13.8 Multi-agent sistemler

- **Temel felsefe:** Tek bir ajana her şeyi yaptırmak yerine işi **uzmanlaşmış ajanlara** (microservices mantığıyla) bölmek karmaşıklığı azaltır ve çıktı kalitesini artırır (her ajanın kısa, odaklı prompt'u ve az sayıda aracı olur).
- **Koordinasyon modelleri:**

| Model | Yapı | Nasıl çalışır |
|---|---|---|
| **Supervisor** | Ağaç | Merkezi bir ajan işleri uzmanlara dağıtır ve çıktıları birleştirir |
| **Swarm / Handoff** | Graf | Ajanlar işi durum bilgisini (state) birbirlerine **devrederek** peer-to-peer yönetir |

Multi-agent konuşmanın erken ve çok atıf alan çerçevesi AutoGen'in figürü bu fikirleri bir arada gösterir: solda her **conversable agent** LLM, insan ve araç (kod çalıştırma) bileşenleriyle özelleştirilir; ortada ajanlar birbirleriyle konuşur ve bu konuşmalar **joint chat** (eşler arası, swarm'a yakın) ya da **hierarchical chat** (bir yöneticinin altında, supervisor'a yakın) olarak kurulabilir; sağda örnek akış: asistan ajan kod yazar, kullanıcı-proxy ajan kodu çalıştırıp hatayı geri bildirir, asistan düzeltir.

![AutoGen: ajan özelleştirme (LLM / insan / araç), esnek konuşma kalıpları (joint chat, hierarchical chat) ve hisse grafiği çizdiren örnek iki-ajanlı konuşma.](../../../LLM/fig/paper_wu2023_fig1.png)

> Figür: Wu et al. (2023), *AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation*, Figure 1 — [arXiv:2308.08155](https://arxiv.org/abs/2308.08155)

- **Framework karşılaştırması:**

| | **CrewAI** | **LangGraph** |
|---|---|---|
| Soyutlama | Rol (role), hedef (goal), backstory odaklı ajanlar + task'lar | Durum grafiği (`StateGraph`), düğümler (nodes), kenarlar (edges) |
| Akış | Lineer / hiyerarşik süreçler (`Process.sequential`, `Process.hierarchical`) | Döngüler (cycles), koşullu kenarlar, açık state |
| Güçlü yanı | Hızlı prototipleme (saatler içinde) | Döngü ve **human-in-the-loop** gerektiren production sistemleri (checkpointer, `interrupt()`) |

```python
from crewai import Crew, Process

# Example: Creating a crew with a sequential process
crew = Crew(
    agents=my_agents,
    tasks=my_tasks,
    process=Process.sequential
)
```

> Kaynak: [CrewAI Docs — Processes](https://docs.crewai.com/en/concepts/processes) — "Process Implementation" örneği (kısaltılmıştır: hierarchical örneği çıkarıldı; o sürümde `manager_llm` veya `manager_agent` zorunlu). Sequential'da task'lar listedeki sırayla çalışır, bir task'ın çıktısı sonrakine bağlam olur.

LangGraph'te en küçük uçtan uca örnek:

```python
from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    text: str


def node_a(state: State):
    return {"text": state["text"] + "a"}


graph = (
    StateGraph(State)
    .add_node("node_a", node_a)
    .add_edge(START, "node_a")
    .add_edge("node_a", END)
    .compile()
)

graph.invoke({"text": ""})
# {'text': 'a'}
```

> Kaynak: [LangGraph Docs — Graph API overview](https://docs.langchain.com/oss/python/langgraph/graph-api) — "smallest end-to-end example". Node'lar state'in **güncellenecek kısmını** döndürür; `compile()` grafın `START`'tan bir giriş noktası olduğunu ve kenarların var olan node'lara gittiğini kontrol eder.

Notumdaki kod-review örneği aynı kalıpta (ajanlar arası veri akışı paylaşılan bir `TypedDict` üzerinden):

```python
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

class ReviewState(TypedDict):
    code: str
    bugs: list[str]
    summary: str

def bug_finder(state: ReviewState):
    # Model mantığı buraya gelir
    return {"bugs": ["Syntax error at line 5"]}

# Grafı oluşturma
graph = StateGraph(ReviewState)
graph.add_node("finder", bug_finder)
graph.add_edge(START, "finder")
graph.add_edge("finder", END)
app = graph.compile()
```

> Not: bu örnek, yukarıdaki LangGraph doküman örneğinden uyarlanmıştır (notumdan; eksik `TypedDict` importu eklendi).

### 13.9 Agentic RAG

- **Naive RAG vs Agentic RAG:** Naive RAG'de **"k doküman getir ve cevapla"** şeklinde sabit bir akış vardır (Ünite 7). Agentic RAG'de retrieval, ajanın dinamik olarak **ne zaman, nereden, kaç kez** çağıracağına karar verdiği bir **araçtır**.
- **Yeni yetenekler:**
  1. **Query rewriting:** Ajan soruyu yetersiz bulursa aramadan önce yeniden yazar.
  2. **Query routing:** SQL, vektör DB veya knowledge graph arasından doğru kaynağı seçer.
  3. **Multi-hop retrieval:** İlk aramadan öğrendikleriyle ikinci bir arama yapar ("X'in CEO'sunun mezun olduğu üniversite?" → önce CEO, sonra üniversite).
  4. **Self-correction:** Kendi cevabını okuyup eksik yerleri fark ederse tekrar dokümanlara gider (Self-RAG, Asai et al., 2023; Corrective RAG, Yan et al., 2024).

En basit Agentic RAG biçimi, query routing yapan tek bir ajandır: sorgu doğrudan bir vektör DB'ye gitmez; bir **retrieval router agent** hangi araca (vektör arama X, vektör arama Y, web search) gideceğine karar verir, getirilenleri LLM'e verir. Naive RAG'deki sabit "getir ve cevapla" hattının yerini ajanın kararı alır.

![Single-agent Agentic RAG: Query → Prompt → Retrieval Router Agent; ajan araçlar (Vector Search X, Vector Search Y, Web Search) ve veri kaynakları arasından seçim yapıyor, sonuç LLM ile cevaba dönüşüyor.](../../../LLM/fig/paper_singh2025_fig16.png)

> Figür: Singh et al. (2025), *Agentic Retrieval-Augmented Generation: A Survey on Agentic RAG*, Figure 16 — [arXiv:2501.09136](https://arxiv.org/abs/2501.09136)

**Dinamik eşik mantığı.** Sınavda arama sonucunun `score` değerine göre ajanın karar vermesi istenebilir:

```python
def run_agentic_rag(question, max_iters=5):
    messages = [{"role": "user", "content": question}]
    for _ in range(max_iters):
        r = llm.generate_tool_call(messages)
        if r.stop_reason != "tool_use":
            return r.text
        obs = vector_store.search(**r.input)
        # Benzerlik skoru düşükse: self-correction / refusal sinyali
        if obs.score < 0.7:
            messages.append({"role": "user", "content": "Yeterli bilgi yok, aramayı genişlet."})
        else:
            messages.append({"role": "user", "content": str(obs)})
    return "Dokümanlarda yeterli bilgi bulamadım."  # graceful refusal
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (şematik; notumdaki sürümde `messages` tanımsızdı ve LLM'e geri verilmiyordu — düzeltildi).

### 13.10 Design reasoning ve failure analysis (Module 2, sınav hazırlığı)

- **Analiz 1 — Neden multi-agent her zaman daha iyi değildir?** Görev çok basitse (tek araçla çözülebiliyorsa) multi-agent kullanımı **gereksiz maliyet ve gecikme (latency)** yaratır; ayrıca ajanlar arası devirlerde bilgi kaybı ve hata yayılımı olur.
- **Analiz 2 — Agentic RAG'in naive RAG'e göre en büyük avantajı?** **Graceful refusal** (zarif reddetme): ajan dokümanlarda cevap yoksa bunu fark edip halüsinasyon görmek yerine "bulamadım" diyebilir.
- **Hata tespiti:** Bir plan-yürüt sisteminde ajan hep **aynı ilk adımı** atıyorsa, bu **re-planning** mantığında bir hata olduğunu veya ajanın başarısızlık sinyalini (observation) doğru alamadığını gösterir.

**PhD TA tavsiyesi:** Sınavda bir kod parçasında `Process.sequential` (CrewAI) veya `add_edge(START, "node_a")` (LangGraph) görürsen, bunların sistemin **otonomisini** nasıl kısıtladığını veya yönlendirdiğini düşün. Sabit kenarlar = geliştiricinin belirlediği akış (workflow); ajanın otonomisi grafın içindeki **döngüsel (cycle)** ve koşullu bağlantıların varlığıyla doğrudan ilişkilidir.

### Sık yapılan hatalar / sınav tuzakları

- "LLM aracı çalıştırır" demek: host çalıştırır; LLM sadece yapılandırılmış istek üretir.
- Tool sonucunu geri beslerken modelin `tool_use` mesajını geçmişe eklememek veya `tool_use_id`'yi yanlış eşlemek → API hatası veya modelin sonucu "görmemesi".
- `max_iters` / token bütçesi koymamak → infinite loop, cost runaway.
- `stop_reason == "max_tokens"`'u final cevap sanmak.
- Web/doküman içeriğindeki talimatları sistem talimatı gibi işlemek (indirect prompt injection).
- Her problemi multi-agent ile çözmeye çalışmak; basit görevde tek ajan + iyi tool daha ucuz ve güvenilir.
- Belirsiz tool açıklamaları ve "Error" gibi bilgisiz hata mesajları → model kendini düzeltemez.

### Endüstride

- API seviyesinde tool use: Anthropic Messages API (`tools`, `tool_use` / `tool_result`), OpenAI function calling; JSON Schema ile araç tanımı.
- Framework'ler: **LangGraph** (state graph, checkpointer, HITL), **CrewAI** (rol tabanlı ekipler), LlamaIndex agents (RAG odaklı), OpenAI Agents SDK, Claude Agent SDK.
- Agentic RAG pratikte: önce sorgu yeniden yazma + routing, sonra skor eşiğiyle "yeterli bağlam var mı?" kontrolü, yoksa genişletme veya ret.
- Gözlemlenebilirlik: her Thought/Action/Observation adımı trace'lenir (LangSmith, Langfuse) — Ünite 14'teki trajectory eval'ın ham verisi budur.

### Kaynaklar

- Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th ed.), Ch. 2 "Intelligent Agents". [Resmî kitap sayfası](https://aima.cs.berkeley.edu/)
- Yao, S., et al. (2022). *ReAct: Synergizing Reasoning and Acting in Language Models.* ICLR 2023. [arXiv:2210.03629](https://arxiv.org/abs/2210.03629)
- Schick, T., et al. (2023). *Toolformer: Language Models Can Teach Themselves to Use Tools.* [arXiv:2302.04761](https://arxiv.org/abs/2302.04761)
- Greshake, K., et al. (2023). *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection.* [arXiv:2302.12173](https://arxiv.org/abs/2302.12173)
- Wang, L., et al. (2023). *Plan-and-Solve Prompting.* ACL. [arXiv:2305.04091](https://arxiv.org/abs/2305.04091)
- Wu, Q., et al. (2023). *AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation.* [arXiv:2308.08155](https://arxiv.org/abs/2308.08155)
- Singh, A., Ehtesham, A., Kumar, S., & Talaei Khoei, T. (2025). *Agentic Retrieval-Augmented Generation: A Survey on Agentic RAG.* [arXiv:2501.09136](https://arxiv.org/abs/2501.09136)
- Liu, N. F., et al. (2023). *Lost in the Middle: How Language Models Use Long Contexts.* TACL. [arXiv:2307.03172](https://arxiv.org/abs/2307.03172)
- Asai, A., et al. (2023). *Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection.* [arXiv:2310.11511](https://arxiv.org/abs/2310.11511)
- Yan, S.-Q., et al. (2024). *Corrective Retrieval Augmented Generation.* [arXiv:2401.15884](https://arxiv.org/abs/2401.15884)
- Dokümantasyon: [Claude API — Tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview), [LangGraph — Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api), [CrewAI — Processes](https://docs.crewai.com/en/concepts/processes)
