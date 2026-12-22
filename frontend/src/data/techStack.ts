/**
 * What adviSU is built with and why, for developers (`/scrum?view=stack`).
 *
 * `where` paths are checked against the repository by src/test/tech-stack.test.ts. Measured results
 * live in docs/evaluation_summary_202612.md and on `/dev`; this page links there instead of
 * repeating numbers.
 */

export interface Bilingual {
  tr: string;
  en: string;
}

export interface Tech {
  name: string;
  use: Bilingual;
  /** Repository path to start reading from. */
  where?: string;
  learn: string;
}

export interface TechGroup {
  id: string;
  title: Bilingual;
  items: Tech[];
}

export type MethodStatus = "used" | "tested" | "planned";

export interface Method {
  name: Bilingual;
  what: Bilingual;
  status: MethodStatus;
  where?: string;
  learn: string;
}

export interface MethodGroup {
  id: string;
  title: Bilingual;
  items: Method[];
}

const NOTES = "https://github.com/mesely/adviSU/blob/dev/docs/handbook";

/** A question's way through the system, one layer per row. */
export const LAYERS: Array<{ title: Bilingual; body: Bilingual; where: string }> = [
  {
    title: { tr: "İstemciler", en: "Clients" },
    body: {
      tr: "Web (Next.js) ve mobil (Flutter) aynı API'yi kullanır. Akademik hesap yapmaz, sadece cevabı gösterir.",
      en: "Web (Next.js) and mobile (Flutter) use the same API. They compute nothing academic, they only show the answer.",
    },
    where: "frontend/src/app",
  },
  {
    title: { tr: "API", en: "API" },
    body: {
      tr: "FastAPI. Kimlik doğrulama, güvenlik kontrolleri, günlük hak ve cevabın canlı akışı burada.",
      en: "FastAPI. Authentication, safety checks, the daily allowance and answer streaming live here.",
    },
    where: "server/main.py",
  },
  {
    title: { tr: "Akademik motorlar", en: "Academic engines" },
    body: {
      tr: "Mezuniyet, önkoşul, GPA ve program çakışması normal kodla hesaplanır. Yeterli veri varsa model hiç çağrılmaz.",
      en: "Graduation, prerequisites, GPA and timetable conflicts are computed in plain code. With enough data, no model is called.",
    },
    where: "server/modules/degree_audit.py",
  },
  {
    title: { tr: "Bilgi getirme", en: "Retrieval" },
    body: {
      tr: "Resmî müfredat ve ders içeriklerinden ilgili parçalar bulunur. Önce program ve döneme göre süzülür.",
      en: "Finds the relevant passages in official curricula and syllabi, after filtering by program and term.",
    },
    where: "server/retrieval_lab/pipeline.py",
  },
  {
    title: { tr: "Cevap modeli", en: "Answer model" },
    body: {
      tr: "Bulunan kaynaklarla cevabı yazar. Bugün yerelde Llama 3.1 8B, istenirse Groq. v1.1 hedefi: kendi eğittiğimiz Bilge.",
      en: "Writes the answer from those sources. Today: Llama 3.1 8B locally, Groq on request. v1.1 goal: our own trained Bilge.",
    },
    where: "server/modules/llm_providers.py",
  },
  {
    title: { tr: "Doğrulama", en: "Validation" },
    body: {
      tr: "Her iddia kaynakla karşılaştırılır. Desteklenmeyen cevap gösterilmez, sistem bilmediğini söyler.",
      en: "Every claim is compared with its source. An unsupported answer is not shown; the system says it does not know.",
    },
    where: "server/modules/claim_coverage.py",
  },
  {
    title: { tr: "Veri", en: "Data" },
    body: {
      tr: "Resmî veriler Git'teki JSONL dosyalarında. Kullanıcı, sohbet ve bu pano MongoDB'de.",
      en: "Official data is JSONL in Git. Users, conversations and this board are in MongoDB.",
    },
    where: "data",
  },
];

export const TECH_GROUPS: TechGroup[] = [
  {
    id: "languages",
    title: { tr: "Yazılım dilleri", en: "Languages" },
    items: [
      { name: "Python 3.12", use: { tr: "API, akademik motorlar, bilgi getirme, ölçümler", en: "API, academic engines, retrieval, benchmarks" }, where: "server", learn: "https://docs.python.org/3.12/tutorial/" },
      { name: "TypeScript", use: { tr: "Web uygulamasının tamamı", en: "The whole web app" }, where: "frontend/src", learn: "https://www.typescriptlang.org/docs/handbook/intro.html" },
      { name: "Dart", use: { tr: "Mobil uygulama", en: "The mobile app" }, where: "mobile/lib", learn: "https://dart.dev/language" },
      { name: "CSS", use: { tr: "Tailwind sınıfları ve tasarım değişkenleri", en: "Tailwind classes and design variables" }, where: "frontend/src/index.css", learn: "https://developer.mozilla.org/en-US/docs/Web/CSS" },
      { name: "Shell", use: { tr: "Yerel servis ve bellek koruma betikleri", en: "Local service and memory-guard scripts" }, where: "local_llm", learn: "https://www.gnu.org/software/bash/manual/bash.html" },
    ],
  },
  {
    id: "backend",
    title: { tr: "Backend", en: "Backend" },
    items: [
      { name: "FastAPI + Uvicorn", use: { tr: "HTTP API ve canlı cevap akışı", en: "HTTP API and live answer streaming" }, where: "server/main.py", learn: "https://fastapi.tiangolo.com/tutorial/" },
      { name: "Pydantic", use: { tr: "Gelen verinin doğrulanması", en: "Validation of incoming data" }, where: "server/modules/project_board.py", learn: "https://docs.pydantic.dev/latest/" },
      { name: "MongoDB + Motor", use: { tr: "Kullanıcı, profil, sohbet ve pano kayıtları", en: "Users, profiles, conversations and the board" }, where: "server/modules/mongodb.py", learn: "https://motor.readthedocs.io/en/stable/tutorial-asyncio.html" },
      { name: "Redis", use: { tr: "Birden çok sunucuda ortak kullanım sınırı (isteğe bağlı)", en: "Shared usage limits across several servers (optional)" }, where: "server/modules/rate_limit_backends.py", learn: "https://redis.io/docs/latest/develop/" },
      { name: "httpx", use: { tr: "Model sağlayıcılarına bağlantı", en: "Connection to model providers" }, where: "server/modules/llm_providers.py", learn: "https://www.python-httpx.org/" },
      { name: "pytest", use: { tr: "Backend testleri", en: "Backend tests" }, where: "server/tests", learn: "https://docs.pytest.org/en/stable/" },
    ],
  },
  {
    id: "web",
    title: { tr: "Web", en: "Web" },
    items: [
      { name: "Next.js (App Router)", use: { tr: "Sayfalar ve derleme. Statik dosya olarak dışa aktarılır", en: "Pages and build, exported as static files" }, where: "frontend/src/app", learn: "https://nextjs.org/docs/app" },
      { name: "React 19", use: { tr: "Arayüz bileşenleri", en: "Interface components" }, where: "frontend/src/components", learn: "https://react.dev/learn" },
      { name: "Tailwind CSS 3", use: { tr: "Stil. Renk ve ölçüler tokens.json'dan gelir", en: "Styling. Colours and sizes come from tokens.json" }, where: "frontend/src/design/tokens.json", learn: "https://v3.tailwindcss.com/docs/utility-first" },
      { name: "Radix UI", use: { tr: "Erişilebilir temel bileşenler", en: "Accessible primitives" }, where: "frontend/src/components/ui", learn: "https://www.radix-ui.com/primitives/docs/overview/introduction" },
      { name: "react-markdown + KaTeX", use: { tr: "Cevaplardaki tablo ve formüller", en: "Tables and formulas in answers" }, where: "frontend/src/components/chat/ChatMessages.tsx", learn: "https://katex.org/docs/supported" },
      { name: "Vitest + Testing Library", use: { tr: "Web testleri", en: "Web tests" }, where: "frontend/src/test", learn: "https://testing-library.com/docs/react-testing-library/intro/" },
    ],
  },
  {
    id: "mobile",
    title: { tr: "Mobil", en: "Mobile" },
    items: [
      { name: "Flutter", use: { tr: "Tek kodla iOS ve Android", en: "iOS and Android from one codebase" }, where: "mobile/lib", learn: "https://docs.flutter.dev/get-started/learn-flutter" },
    ],
  },
  {
    id: "ai",
    title: { tr: "Yapay zekâ", en: "AI" },
    items: [
      { name: "sentence-transformers (multilingual-e5)", use: { tr: "Metni anlam vektörüne çevirme ve soru türünü anlama", en: "Turning text into vectors and detecting the question type" }, where: "server/retrieval_lab/dense.py", learn: "https://sbert.net/" },
      { name: "scikit-learn", use: { tr: "Soru türü sınıflandırıcısı", en: "Question-type classifier" }, where: "server/modules/intent_detector.py", learn: "https://scikit-learn.org/stable/user_guide.html" },
      { name: "MLX", use: { tr: "Modeli Mac'in GPU'sunda çalıştırma. Docker'da çalışmaz", en: "Runs the model on the Mac's GPU. Does not work in Docker" }, where: "local_llm/mlx_server.py", learn: "https://ml-explore.github.io/mlx/build/html/index.html" },
      { name: "Llama 3.1 8B (3-bit)", use: { tr: "Bugünkü yerel cevap modeli", en: "Today's local answer model" }, where: "local_llm/README.md", learn: "https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct" },
      { name: "Bilge-9B-base", use: { tr: "v1.1'de eğiteceğimiz Türkçe model (henüz kullanılmıyor)", en: "The Turkish model we will train for v1.1 (not in use yet)" }, where: "docs/project/bilge_plan_202612_tr.md", learn: "https://bilge.gov.tr/license" },
      { name: "PyTorch, PEFT, TRL", use: { tr: "Bilge eğitimi, Google Colab'da (planlandı)", en: "Bilge training on Google Colab (planned)" }, where: "docs/project/COLAB.md", learn: "https://huggingface.co/docs/trl/sft_trainer" },
    ],
  },
  {
    id: "operations",
    title: { tr: "Geliştirme ve yayın", en: "Development and deployment" },
    items: [
      { name: "Docker Compose", use: { tr: "Bütün servisler ve testler tek komutla", en: "All services and tests with one command" }, where: "docker-compose.dev.yml", learn: "https://docs.docker.com/compose/" },
      { name: "nginx", use: { tr: "Web dosyalarını sunar, /api isteklerini backend'e iletir", en: "Serves the web files and forwards /api to the backend" }, where: "frontend/nginx.conf", learn: "https://nginx.org/en/docs/beginners_guide.html" },
      { name: "Git + GitHub", use: { tr: "Günlük iş doğrudan dev dalına gider", en: "Daily work goes straight to the dev branch" }, where: "docs/project/BRANCHING.md", learn: "https://git-scm.com/book/en/v2" },
      { name: "Render", use: { tr: "dev dalındaki her değişikliği yayınlar", en: "Publishes every change on the dev branch" }, where: "render.yaml", learn: "https://render.com/docs/infrastructure-as-code" },
    ],
  },
];

export const METHOD_GROUPS: MethodGroup[] = [
  {
    id: "retrieval",
    title: { tr: "Bilgi getirme", en: "Retrieval" },
    items: [
      { name: { tr: "RAG", en: "RAG" }, what: { tr: "Model ezberden değil, bulunan resmî kaynaktan cevap verir.", en: "The model answers from retrieved official sources, not from memory." }, status: "used", where: "docs/pipeline_architecture.md", learn: "https://arxiv.org/abs/2005.11401" },
      { name: { tr: "BM25F", en: "BM25F" }, what: { tr: "Kelime eşleşmesi. Ders kodu ve başlık gibi alanlara ayrı ağırlık verir.", en: "Keyword matching with separate weights for fields such as course code and title." }, status: "used", where: "server/retrieval_lab/sparse.py", learn: `${NOTES}/LLM/07_semantic_search_rag.md` },
      { name: { tr: "Dense retrieval", en: "Dense retrieval" }, what: { tr: "Aynı kelimeler geçmese de anlamı yakın metni bulur.", en: "Finds text with a similar meaning even without shared words." }, status: "used", where: "server/retrieval_lab/dense.py", learn: "https://arxiv.org/abs/2402.05672" },
      { name: { tr: "Reciprocal Rank Fusion", en: "Reciprocal Rank Fusion" }, what: { tr: "Kelime ve anlam aramasının sıralamalarını birleştirir.", en: "Merges the keyword and meaning rankings." }, status: "used", where: "server/retrieval_lab/fusion.py", learn: `${NOTES}/LLM/07_semantic_search_rag.md` },
      { name: { tr: "Üst veriyle süzme", en: "Metadata filtering" }, what: { tr: "Sıralamadan önce sadece öğrencinin programı ve dönemi kalır.", en: "Only the student's program and term remain before ranking." }, status: "used", where: "server/modules/retrieval_policy.py", learn: `${NOTES}/LLM/07_semantic_search_rag.md` },
      { name: { tr: "Cross-encoder ile yeniden sıralama", en: "Cross-encoder reranking" }, what: { tr: "Ölçüldü. Yapısal yönlendirmeden sonra ek kazanç kalmadığı için kapalı.", en: "Measured. Off, because it adds nothing after structural routing." }, status: "tested", where: "server/retrieval_lab/rerank.py", learn: "https://sbert.net/examples/cross_encoder/applications/README.html" },
    ],
  },
  {
    id: "answers",
    title: { tr: "Cevap ve güvenlik", en: "Answers and safety" },
    items: [
      { name: { tr: "Kodla hesap, modelle anlatım", en: "Code computes, the model explains" }, what: { tr: "Kredi, önkoşul ve çakışma sonuçları koddan gelir.", en: "Credits, prerequisites and conflicts come from code." }, status: "used", where: "server/modules/degree_audit.py", learn: "https://github.com/mesely/adviSU/blob/dev/docs/pipeline_architecture.md" },
      { name: { tr: "Kaynağa dayanma kontrolü", en: "Grounding check" }, what: { tr: "Cevaptaki her iddia, kaynak metinde aranır.", en: "Every claim in the answer is looked up in the source text." }, status: "used", where: "server/modules/claim_coverage.py", learn: "https://arxiv.org/abs/2309.15217" },
      { name: { tr: "Güvenle çekimser kalma", en: "Safe abstention" }, what: { tr: "Kanıt yetersizse tahmin yerine 'bilmiyorum' der.", en: "Says it does not know instead of guessing when evidence is thin." }, status: "used", where: "server/modules/confidence.py", learn: `${NOTES}/LLM/07_semantic_search_rag.md` },
      { name: { tr: "Prompt injection savunması", en: "Prompt-injection defence" }, what: { tr: "Soruda veya belgede saklanan talimatlar uygulanmaz.", en: "Instructions hidden in a question or document are not followed." }, status: "used", where: "server/modules/guardrails.py", learn: "https://genai.owasp.org/llmrisk/llm01-prompt-injection/" },
      { name: { tr: "Niyet sınıflandırma ve kalibrasyon", en: "Intent classification and calibration" }, what: { tr: "Sorunun türünü bulur. Emin değilse kurallara döner.", en: "Finds the kind of question, and falls back to rules when unsure." }, status: "used", where: "server/modules/intent_detector.py", learn: "https://arxiv.org/abs/1706.04599" },
    ],
  },
  {
    id: "training",
    title: { tr: "Bilge eğitimi (v1.1)", en: "Bilge training (v1.1)" },
    items: [
      { name: { tr: "SFT", en: "SFT" }, what: { tr: "Ham modele örnek soru-cevaplarla cevap vermeyi öğretir.", en: "Teaches the base model to answer, from example questions and answers." }, status: "planned", where: "docs/project/bilge_plan_202612_tr.md", learn: `${NOTES}/LLM/11_fine_tuning_peft_alignment.md` },
      { name: { tr: "RAFT", en: "RAFT" }, what: { tr: "Eğitim örneklerine yanıltıcı kaynaklar da konur, model doğrusunu seçmeyi öğrenir.", en: "Training examples include distracting sources, so the model learns to pick the right one." }, status: "planned", where: "docs/project/ROADMAP_v1.1.md", learn: "https://arxiv.org/abs/2403.10131" },
      { name: { tr: "QLoRA", en: "QLoRA" }, what: { tr: "Modelin tamamı yerine küçük ek katmanlar eğitilir, tek GPU yeter.", en: "Trains small extra layers instead of the whole model, so one GPU is enough." }, status: "planned", where: "docs/project/COLAB.md", learn: "https://arxiv.org/abs/2305.14314" },
      { name: { tr: "Quantization (3-bit)", en: "Quantization (3-bit)" }, what: { tr: "Modeli küçültür, 8 GB bellekli Mac'e sığdırır.", en: "Shrinks the model so it fits a Mac with 8 GB of memory." }, status: "used", where: "local_llm/stream_quantize.py", learn: `${NOTES}/LLM/10_llm_optimization_turboquant.md` },
      { name: { tr: "DPO", en: "DPO" }, what: { tr: "Kaynağa sadakat hedefin altında kalırsa v1.2'de denenecek.", en: "To be tried in v1.2 if faithfulness stays below the target." }, status: "planned", where: "docs/project/ROADMAP_v1.1.md", learn: "https://arxiv.org/abs/2305.18290" },
    ],
  },
  {
    id: "measurement",
    title: { tr: "Ölçüm", en: "Measurement" },
    items: [
      { name: { tr: "Recall@k, Hit@k, MRR", en: "Recall@k, Hit@k, MRR" }, what: { tr: "Doğru kaynak ilk k sonuçta mı?", en: "Is the right source in the first k results?" }, status: "used", where: "server/retrieval_lab/metrics.py", learn: `${NOTES}/LLM/07_semantic_search_rag.md` },
      { name: { tr: "Ön kayıt ve tek okumalık test", en: "Preregistration and one-time test" }, what: { tr: "Karar kuralı önceden yazılır, test seti bir kez okunur.", en: "The decision rule is written first and the test split is read once." }, status: "used", where: "docs/retrieval_v2_preregistration.md", learn: `${NOTES}/LLM/12_llm_evaluation.md` },
      { name: { tr: "LLM hakem", en: "LLM as a judge" }, what: { tr: "Cevapları başka aileden bir model puanlar, insan etiketiyle karşılaştırılır.", en: "A model from another family grades answers, checked against human labels." }, status: "used", where: "server/evaluation/rag_eval.py", learn: "https://arxiv.org/abs/2306.05685" },
    ],
  },
];
