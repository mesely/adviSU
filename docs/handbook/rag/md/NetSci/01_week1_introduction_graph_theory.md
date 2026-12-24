---
course: NetSci
course_title: "Network Science (CS 414)"
title: "Week 1 — Introduction and Graph Theory Basics"
language: tr
source: NetSci/01_week1_introduction_graph_theory.md
covers:
  - "Complex network'ler neden her yerde: Bluetooth, internet, Wikipedia, beyin, protein ağları."
  - "Königsberg köprüleri ve **Euler teoremi**; network türleri (undirected, directed, weighted, bipartite, multiplex)."
  - "**Representation**: adjacency matrix ve representation learning (Node2Vec, GraphSAGE), graph'ların neden zor olduğu."
  - "Temel network özellikleri: **degree**, **strength**, **density**, **degree distribution**."
  - "**Path** kavramları: $A^n$ ile path sayma, shortest path, diameter, average path length, Euler ve Hamilton path."
  - "**Connectivity**: connected component, bridge, giant component, strongly/weakly connected, in/out-component."
sections:
  - {line: 41, title: "1. Introduction: complex network'ler her yerde"}
  - {line: 52, title: "2. Königsberg köprüleri ve Euler teoremi"}
  - {line: 90, title: "3. Network Types (ağ türleri)"}
  - {line: 108, title: "4. Representation (gösterim)"}
  - {line: 212, title: "5. Network properties"}
  - {line: 303, title: "6. Paths"}
  - {line: 413, title: "7. Connectivity of undirected graphs"}
  - {line: 434, title: "8. Connectivity of directed graphs"}
  - {line: 456, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 467, title: "Endüstride"}
  - {line: 475, title: "Kaynaklar"}
---

## Week 1 — Introduction and Graph Theory Basics

**Bu bölümde:**

- Complex network'ler neden her yerde: Bluetooth, internet, Wikipedia, beyin, protein ağları.
- Königsberg köprüleri ve **Euler teoremi**; network türleri (undirected, directed, weighted, bipartite, multiplex).
- **Representation**: adjacency matrix ve representation learning (Node2Vec, GraphSAGE), graph'ların neden zor olduğu.
- Temel network özellikleri: **degree**, **strength**, **density**, **degree distribution**.
- **Path** kavramları: $A^n$ ile path sayma, shortest path, diameter, average path length, Euler ve Hamilton path.
- **Connectivity**: connected component, bridge, giant component, strongly/weakly connected, in/out-component.

> Bu haftanın konuları Barabási, *Network Science*, Chapter 1 ("Introduction") ve Chapter 2 ("Graph Theory") ile örtüşüyor ([Ch. 1](http://networksciencebook.com/chapter/1), [Ch. 2](http://networksciencebook.com/chapter/2)).

### 1. Introduction: complex network'ler her yerde

Complex network'ler her yerdeymiş.

- **Bluetooth** bir social network olabilir; muhtemelen bağlandıkların senin close friends'indir (yakın arkadaşların). Bunu şöyle düşün: Telefonun bir node, Bluetooth ile bağlandığın her arkadaşının telefonu da başka bir node. Aradaki Bluetooth bağlantısı da sizi birbirinize bağlayan görünmez bir edge'dir.
- En bilineni **internet**. İnternetin iki tipi var:
  - **Fiziksel** olarak bakarsan router'lar, ethernet kabloları, Wi-Fi ve IoT cihazları connection'ları (bağlantıları) oluşturur.
  - Daha **abstract** (soyut) bir seviyeye gidersek, hangi website'nin başka bir website'ye link verdiğine bakarız. Bunları Wikipedia gibi **information network**'ler (bilgi ağları) olarak düşünebiliriz. Sayfadan sayfaya tıkladığın her link, iki node'u birbirine bağlayan yönlü bir edge'dir.
- Bunun dışında academic network'ler (akademik ağlar), social network'ler, biological network'ler (biyolojik ağlar) veya protein interaction network'ler (protein etkileşim ağları) gibi birçok farklı ağ türü vardır.
- **Brain** (beyin) de bir network'tür. Elektriksel aktivite seviyesinde nöronlar *fire together* (birlikte ateşlenir) ve *correlated functioning* (birlikte, ilişkili çalışma) oluştururlar. Bunu bir stadyumda aynı anda tezahürat yapan taraftarların oluşturduğu senkronize bir dalga gibi düşün; tek tek nöronlar (node'lar) uyum içinde aynı anda aktifleşerek o büyük dalgayı, yani karmaşık düşünceleri ve işlevleri oluşturur.

### 2. Königsberg köprüleri ve Euler teoremi

1735: Euler'in Königsberg'in yedi köprüsü problemini çözdüğü yıl (çözümünü 1735'te St. Petersburg Akademisi'ne sundu; makale 1741'de yayımlandı). Bu çalışma graph theory'nin başlangıcı sayılır.

![Königsberg'in dört kara parçası (A, B, C, D) ve yedi köprüsü (a–g): Euler'in graph gösterimi](../../../NetSci/fig/w1_konigsberg.png)

- Soru: Her köprüden **tam bir kez** geçerek şehri turlayabilir miyiz?
- Euler kara parçalarını node, köprüleri edge yaptı. Degree'ler: $A=5$, $B=3$, $C=3$, $D=3$. Dört node'un da degree'si tek, bu yüzden böyle bir tur **yok**.

**Euler's theorem (Euler teoremi):**

- Eğer bir graph'ta tek sayılı degree'ye (**odd degree**) sahip **ikiden fazla** node varsa, o graph üzerinde her edge'den sadece bir kez geçerek turlayabileceğin bir path (yol) yoktur.
- Eğer bir graph **connected** (bağlı) ise ve hiç odd degree'li node'u yoksa (yani tüm node'ların degree'si çift sayıysa), kesinlikle en az bir tane Euler path'i vardır. Hatta bu path başladığı node'da biter: buna **Euler circuit** (Euler cycle) denir.
- Connected bir graph'ta **tam iki** odd degree node varsa da Euler path vardır; ama path bu iki node'dan birinde başlayıp diğerinde bitmek zorundadır.

Bu teoremi bir kargo firmasının dağıtım rotası gibi düşün. Bir şehre girdin ve işini bitirip çıktın; bu, o şehir için 2 yol (edge) kullandın demektir ve degree'si çift sayı olur. Eğer bir şehre (node'a) giden yolların sayısı tek sayıysa, ya turunu o şehirde bitirmek zorundasın ya da turuna baştan oradan başlamış olman gerekir. Tüm sistemi hiçbir yoldan iki kere geçmeden dolaşabilmen için, tek numaralı yola sahip en fazla iki şehir (biri başlangıç, biri bitiş) olabilir. Daha fazlası varsa, lojistik aracın bir yerlerde tıkanır ve mecburen aynı edge'den ikinci kez geçmek zorunda kalır!

![Tam iki odd degree node'u (E ve F, degree 3) olan graph: Euler path vardır](../../../NetSci/fig/w1_euler_path_example.png)

Bu graph'ta tam olarak 2 tane odd degree node var (E ve F node'ları, ikisinin de degree'si 3). Odd degree'li node sayısı 2'den fazla olmadığı için, bu graph üzerinde bir Euler path'i bulmak mümkündür. Yani kargo aracı örneğimizdeki gibi, E'den başlayıp F'de bitirerek (veya tam tersi) hiçbir edge'den ikinci kez geçmeden tüm ağı turlayabilirsin.

NetworkX'te kontrol:

```python
>>> G = nx.Graph([(0, 1), (1, 2), (0, 2)])
>>> G.add_node(3)
>>> nx.has_eulerian_path(G)
False

>>> G.remove_nodes_from(list(nx.isolates(G)))
>>> nx.has_eulerian_path(G)
True
```

> Kaynak: [has_eulerian_path — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.euler.has_eulerian_path.html) — NetworkX, `networkx/algorithms/euler.py`, Examples bölümü ([GitHub permalink, L283–L296](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/euler.py#L283-L296))

Not: Üçgen + tek başına duran node 3 örneğinde ilk sonuç `False`, çünkü isolated node graph'ı disconnected yapıyor; isolated node silinince üçgenin tüm degree'leri çift (2) olduğu için Euler path (hatta circuit) var.

### 3. Network Types (ağ türleri)

![Undirected, directed, weighted + directed, weighted + bipartite ve multiplex (multilayer) network'ler](../../../NetSci/fig/w1_network_types.png)

| Tür | Tanım | Benzetme |
|---|---|---|
| **Undirected** | Edge'lerde yön yok; ilişki karşılıklı | İki yönlü sokak; Facebook arkadaşlığı |
| **Directed** | Edge'lerin yönü okla gösterilir; karşılıklı olmak zorunda değil | Tek yönlü sokak; Twitter'da takip |
| **Weighted + Directed** | Yönlü bağlantıların ağırlığı/kapasitesi var (ok kalınlığı) | A→B günde 10 uçuş, B→A 2 uçuş |
| **Weighted + Bipartite** | Node'lar iki gruba ayrılır; edge sadece farklı gruplar arasında | Hasta–doktor ağı; kalınlık = randevu sayısı |
| **Multiplex (Multilayer)** | Aynı node'lar birden fazla katmanda farklı türde ilişki kurar | Aynı arkadaşla iş ağı + oyun ağı |

- **Undirected**: Node'lar arasındaki edge'lerde yön yoktur. İki node arasındaki ilişki karşılıklıdır. Bunu iki yönlü bir sokak veya Facebook'taki arkadaşlık ilişkisi gibi düşün; ben seninle arkadaşsam, sen de benimle otomatik olarak arkadaşsındır.
- **Directed**: Node'lar arasındaki edge'lerin belirli bir yönü oklarla gösterilir. Bunu tek yönlü bir sokak veya Twitter'daki takip etme olayı gibi düşünebilirsin. Bir node diğerine bağlanabilir ama bu bağlantının karşılıklı olması zorunlu değildir.
- **Weighted + Directed**: Yönlü bağlantıların aynı zamanda bir ağırlığı veya kapasitesi vardır. Görsellerde bu, okların kalınlığı ile ifade edilir. Örneğin iki şehir arasındaki uçuşları düşün; A şehrinden B şehrine günde 10 uçuş varken (kalın ok), B'den A'ya sadece 2 uçuş (ince ok) olabilir.
- **Weighted + Bipartite**: Bipartite network'lerde node'lar iki belirgin gruba ayrılır ve sadece farklı gruptaki node'lar birbirine bağlanabilir, aynı grup içinde edge bulunmaz. Görseldeki mavi ve kırmızı node'lar bunu temsil eder. Bunu hastalar ve doktorlar ağı olarak düşün; hastalar doktorlara bağlanır ama hastalar kendi aralarında tedavi ağı kurmaz. Weighted kısmı ise hastanın o doktora kaç kez randevu aldığını temsil eden çizginin kalınlığıdır.
- **Multiplex (Multilayer)**: Aynı node'ların birden fazla farklı network katmanında birbiriyle farklı türde ilişkiler kurmasıdır. Bunu gerçek hayattaki sosyal çevren gibi düşün; aynı arkadaşınla hem aynı şirkette çalışıyor olabilirsin (iş ağı katmanı) hem de hafta sonları beraber online oyun oynuyor olabilirsiniz (eğlence ağı katmanı). Node'lar aynı kalsa da aradaki edge'lerin anlamı her katmanda değişir.

### 4. Representation (gösterim)

Representation (gösterim) konusu, yukarıda bahsettiğimiz tüm bu network türlerinin matematiksel formüllerle veya bilgisayarın anlayabileceği sayısal matrisler hâlinde nasıl ifade edileceğine geçişi temsil ediyor.

#### 4.1 Adjacency matrix

En temel gösterim **adjacency matrix** $A$:

$$
A_{ij} =
\begin{cases}
1 & \text{eğer } i \text{ ile } j \text{ arasında link varsa} \\
0 & \text{aksi hâlde}
\end{cases}
$$

- Undirected network'te $A$ simetriktir: $A_{ij}=A_{ji}$.
- Directed network'te $A_{ij}=1$, "$i$'den $j$'ye bir link var" demektir (slayttaki görselde satır = *edge from*, sütun = *edge to*); simetrik olmak zorunda değildir.
- Weighted network'te 1 yerine ağırlık $w_{ij}$ yazılır (görselde gri tonları).
- Self-loop (node'un kendine bağlanması) köşegende ($A_{ii}$) görünür.
- Multiplex network'te her katman kendi bloğunu oluşturur; katmanlar arası (aynı node'un iki kopyası) bağlantılar köşegen dışı bloklarda durur (görselde yeşil kesikli kareler, **supra-adjacency matrix**).

![Undirected (self-loop'lu), weighted + directed ve multiplex network'lerin adjacency matrisleri](../../../NetSci/fig/w1_adjacency_representations.png)

NetworkX'te bir graph'ı NumPy matrisine çevirmek için `nx.to_numpy_array(G)` kullanılır (signature: `to_numpy_array(G, nodelist=None, dtype=None, order=None, multigraph_weight=sum, weight='weight', nonedge=0.0)`, [docs](https://networkx.org/documentation/stable/reference/generated/networkx.convert_matrix.to_numpy_array.html)).

#### 4.2 Representation learning

Her formdaki veri bir network olarak temsil edilebilir. Slaytta verilen örneklere bakarsak; görseller (image), metinler (text), üst veriler (metadata), alıcı–satıcı ilişkileri (user–vendor) veya genotip–fenotip (genome–phenome) eşleşmeleri birer network yapısında kurgulanabilir.

Buradaki temel soru şu: Node'lar için representation'ları (temsilleri) **otomatik olarak öğrenebilir miyiz?** Cevap evet. Elde ettiğimiz bu öğrenilmiş representation'ları herhangi bir **downstream task** (sınıflandırma, link prediction gibi alt görevler) için kullanabiliriz.

Bunu yabancı bir dilin temel mantığını öğrenmek gibi düşünebilirsin; dili (representation'ı) bir kez çözdüğünde, o yeteneği ister makale yazmak ister sohbet etmek için (downstream task'ler) rahatça kullanabilirsin. Orijinal network'teki karmaşık ilişkileri bilgisayarın çok iyi anladığı çok boyutlu koordinatlara (**embedding** uzayına) dönüştürmek (**encode** etmek) işin sırrıdır.

![Orijinal network'teki node'ların embedding space'e encode edilmesi ve öğrenilen representation'ların downstream task'lerde kullanılması](../../../NetSci/fig/w1_embedding_space.png)

#### 4.3 Popüler embedding teknikleri

**Node2Vec** (Grover & Leskovec, 2016): Bu yöntem, doğal dil işleme (NLP) alanında kullanılan word embedding tekniklerinden ilham almıştır. Bildiğin gibi **Word2Vec** makalesi (Mikolov et al., 2013), bir kelimenin vektör temsillerini, o kelimenin etrafındaki bağlama (context), yani kelime dizilimlerine bakarak öğrenen bir model sunmuştu. Kelimelerin birbirine olan anlamsal yakınlığını Word2Vec uzayda nasıl modelliyorsa, Node2Vec de aynı mantığı kelimeler yerine network'teki node'ları koyarak işletir.

![Node2Vec: (1) random walk örnekleme, (2) skip-gram eğitimi, (3) embedding'lerin hesaplanması](../../../NetSci/fig/w1_node2vec_pipeline.png)

1. Algoritma ilk adımda network üzerinde **random walk** (rastgele yürüyüş) yaparak node dizileri oluşturuyor. Bu dizileri arka arkaya gelen kelimelerden oluşan bir cümle gibi düşünebilirsin.
2. İkinci adımda bu dizileri alıp tıpkı NLP'deki gibi bir **skip-gram** modelini eğitiyor.
3. Son adımda (computing embeddings) her bir node'un vektörünü çıkarıyor.

Kısacası sistem node'a "bana komşunu söyle, sana uzayda nerede olduğunu söyleyeyim" diyor.

- Node2Vec'in DeepWalk'tan farkı, random walk'ları iki parametreyle yönlendirmesi: **return parameter** $p$ (geri dönme eğilimi) ve **in-out parameter** $q$ (uzaklaşma eğilimi). $q$ küçükse yürüyüş DFS gibi uzağa gider (community/homophily yakalar); $q$ büyükse BFS gibi yakın çevrede kalır (structural role yakalar).

PyTorch Geometric'in resmî Node2Vec örneği (Cora citation network üzerinde):

```python
device = 'cuda' if torch.cuda.is_available() else 'cpu'
model = Node2Vec(
    data.edge_index,
    embedding_dim=128,
    walk_length=20,
    context_size=10,
    walks_per_node=10,
    num_negative_samples=1,
    p=1.0,
    q=1.0,
    sparse=True,
).to(device)

num_workers = 4 if sys.platform == 'linux' else 0
loader = model.loader(batch_size=128, shuffle=True, num_workers=num_workers)
optimizer = torch.optim.SparseAdam(list(model.parameters()), lr=0.01)


def train():
    model.train()
    total_loss = 0
    for pos_rw, neg_rw in loader:
        optimizer.zero_grad()
        loss = model.loss(pos_rw.to(device), neg_rw.to(device))
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
    return total_loss / len(loader)
```

> Kaynak: [pyg-team/pytorch_geometric — examples/node2vec.py](https://github.com/pyg-team/pytorch_geometric/blob/d1f2f8642387b6e0563d6aee227c39130746c738/examples/node2vec.py#L15-L42) — PyTorch Geometric, `examples/node2vec.py`, L15–L42 (dosyanın başında `Planetoid` ile Cora yüklenir, `data = dataset[0]`)

**GraphSAGE** (Hamilton, Ying & Leskovec, 2017): Bu yöntem, çok büyük graph'lar için ölçeklenebilir (**scalable**) bir representation learning yaklaşımıdır. Komşu node'lardan gelen bilgileri toplayıp mevcut node'un embedding'ini güncellemek için bir **aggregation** (birleştirme/toplama) fonksiyonu öğrenir.

![GraphSAGE: hedef node A'nın embedding'i, komşularının (B, C, D) ve onların komşularının bilgisinin AGGREGATE edilmesiyle hesaplanır](../../../NetSci/fig/w1_graphsage_aggregate.png)

- Bunu kalabalık bir şirketteki dedikodu veya haberleşme ağı gibi düşün; senin o şirketteki konumun ve ne bildiğin (embedding'in), etrafındaki çalışma arkadaşlarından (komşulardan) sana doğru akan bilgilerin sürekli birleştirilip (aggregation) güncellenmesiyle belirlenir.
- Bu yapı sayesinde devasa ağlarda bile sistem tıkanmadan her node'un pozisyonunu öğrenebiliriz. Ayrıca GraphSAGE **inductive**'dir: eğitimde hiç görmediği yeni bir node'a da (komşuları belliyse) embedding üretebilir; Node2Vec ise **transductive**'dir (her node için ayrı bir vektör tablosu öğrenir).

#### 4.4 Neden zordur? (Why it's hard?)

- Çoğu deep learning tekniği, 1D (ses gibi tek boyutlu) veya 2D (görsel gibi iki boyutlu) sinyaller için tasarlanmıştır. Bu tür verilerde **sequence** (dizi) ve **neighborhood** (komşuluk) tanımları çok nettir. Bunu bir satranç tahtası veya dijital bir fotoğrafın pikselleri gibi düşün; kimin kimin yanında olduğu, sağında veya solunda kimin durduğu kusursuz bir ızgara yapısıyla bellidir.
- Ancak graph'lar çok daha karmaşık bir structure'a (yapıya) ve neighborhood'a (komşuluğa) sahiptir. Bunu da karmaşık bir sokak ağı veya devasa bir arkadaş grubundaki etkileşim ağı gibi düşün; kimin kime, hangi yolla ve ne kadar mesafede bağlandığını satranç tahtasındaki gibi basitçe düzenli koordinatlarla ifade edemezsin. Graph yapısı doğası gereği esnek ve düzensizdir: sabit bir node sırası yoktur (**permutation invariance** gerekir), her node'un komşu sayısı farklıdır.

#### 4.5 Representation learning'in faydaları (Benefits of representation learning)

- **No feature engineering**: Veriden özellikleri kendi elimizle, uzmanlık kullanarak tek tek seçip algoritmaya tanıtmamıza gerek kalmaz. Model bunu kendisi öğrenir. Yemek yaparken tüm baharatları miligramına kadar tek tek hesaplamak yerine, zeki bir sistemin malzemelere bakıp en iyi lezzet profilini otomatik olarak çıkarması gibi düşünebilirsin.
- **Working with multi-relational data**: Aynı anda birden fazla farklı ilişki türünü barındıran karmaşık verileri işleyebiliriz. Tıpkı bir insanın aynı anda hem bir şirkette çalışan, hem bir ailenin ferdi, hem de bir müzik grubunun üyesi olması ve tüm bu farklı bağların aynı ağda anlamlı şekilde modellenebilmesi gibi.
- **Representations are dense vectors and capture multiple aspects about the data**: Öğrenilen representation'lar yoğun (**dense**) vektörlerdir ve verinin birçok farklı yönünü yakalar. Bir node'u sadece tek bir özelliğiyle değil; etrafındaki komşuları, ağdaki konumu ve yapısal rolü gibi yüzlerce farklı kriteri küçücük bir sayı dizisine sıkıştırdığını hayal et. Bu sayede o node'un tam bir karakter analizi çıkarılmış olur.
- **Transfer learning to other systems**: Bir graph üzerinde öğrendiğin bu representation'ları alıp tamamen başka bir probleme veya sisteme bilgi olarak aktarabilirsin. Araba kullanmayı bir kez öğrendikten sonra minibüs kullanmayı çok daha hızlı kavraman gibi, model de bir veri setinde edindiği yapısal tecrübeyi başka bir ağdaki problemi çözerken hazır bir zemin olarak kullanabilir.

### 5. Network properties

![Weighted directed (kırmızı) ve weighted undirected (mavi) örnek network'ler; edge üzerindeki sayılar weight](../../../NetSci/fig/w1_weighted_networks.png)

#### 5.1 Degree

**Degree** $k_i$: Bir node'un diğer node'larla olan bağlantı (connection) sayısıdır. Bunu bir partide kaç kişiyle el sıkıştığın gibi veya toplam kaç arkadaşın olduğu gibi düşünebilirsin.

$$
k_i = \sum_{j} A_{ij}, \qquad k_i^{\text{in}} = \sum_j A_{ji}, \qquad k_i^{\text{out}} = \sum_j A_{ij}
$$

- Alttaki mavi **undirected** ağda A node'unun degree'si 2 ($d_A=2$), C node'unun ise 3'tür ($d_C=3$), çünkü sırasıyla 2 ve 3 farklı edge'e temas ediyorlar.
- Üstteki kırmızı **directed** ağda ise işin içine giden (out) ve gelen (in) oklar girer. Tıpkı Twitter'da senin takip ettiklerin (out-degree) ve seni takip edenler (in-degree) gibi.
  - 1 numaralı node'a 1 ok gelir ve ondan 1 ok çıkar ($d_{1,\text{in}}=1$, $d_{1,\text{out}}=1$).
  - 4 numaralı node'a 1 ok gelirken ondan 2 ok çıkar ($d_{4,\text{in}}=1$, $d_{4,\text{out}}=2$).
- Undirected bir network'te toplam degree link sayısının iki katıdır: $\sum_i k_i = 2L$ (her link iki ucu olduğu için iki kez sayılır). Ortalama degree: $\langle k\rangle = 2L/N$.

#### 5.2 Strength

**Strength** $s_i$: Bir node'a bağlı olan weight'lerin (ağırlıkların) toplamıdır.

$$
s_i = \sum_j w_{ij}
$$

Bunu da o arkadaşlarınla olan ilişkilerinin derinliği veya görüşme sıklığın gibi düşün. Biriyle haftada 5 gün görüşüyorsan o edge'in ağırlığı 5'tir, diğeriyle 1 gün görüşüyorsan 1'dir. Artık sadece bağlantı sayısına (degree) değil, bu bağlantıların kalınlığına yani sayısal değerine de bakarız.

- Mavi ağda A node'unun gücü 4'tür ($s_A=4$), çünkü bağlarındaki ağırlıkların toplamı $1+3$'ten gelir.
- C'nin gücü 9'dur ($s_C=9$), çünkü bağları 3, 5 ve 1 değerindedir.
- Kırmızı yönlü ağda 4 numaralı node'a dışarıdan gelen bağın gücü 2'dir ($s_{4,\text{in}}=2$), dışarı giden bağlarının gücü ise $2+5=7$'dir ($s_{4,\text{out}}=7$).

#### 5.3 Density

**Density**: Mevcut bağların (ties) sayısının, olabilecek maksimum (tüm olası) edge sayısına oranıdır.

$$
L_{\max} = \frac{N(N-1)}{2} \quad \text{(undirected)}, \qquad L_{\max} = N(N-1) \quad \text{(directed)}
$$

$$
D_{\text{undirected}} = \frac{L}{L_{\max}} = \frac{2L}{N(N-1)}, \qquad D_{\text{directed}} = \frac{L}{N(N-1)}
$$

- $L_{\max}$ formülü, $N$ tane node'dan oluşan bir sistemde olabilecek en fazla edge sayısını hesaplar. Bunu 5 kişilik bir gruptaki herkesin birbiriyle en yakın arkadaş olması durumu gibi düşün. Kurulabilecek maksimum arkadaşlık kapasitesinin ne kadarının gerçekten dolu olduğunu bu oranla buluruz.
- Herkes herkesle bağlantılıysa density 1'dir (tam dolu), kimse kimseye bağlı değilse 0'dır.
- Mavi renkli yönsüz ağda toplam 6 bağ var: $D = \frac{2\cdot 6}{5\cdot 4} = 0.6$.
- Kırmızı renkli yönlü ağda okların yönü farklılık yaratır (3↔4 çift yönlü olduğu için iki ayrı edge sayılır, toplam 6 directed edge): $D = \frac{6}{5\cdot 4} = 0.3$. Yani yönlü ağda aynı sayıda edge ile potansiyel bağ kapasitesinin sadece yüzde 30'u doldurulabilmiştir.

NetworkX'te `nx.density(G)` tam olarak bu iki formülü uygular (undirected için $2m/(n(n-1))$, directed için $m/(n(n-1))$; [docs](https://networkx.org/documentation/stable/reference/generated/networkx.classes.function.density.html)). Slayttaki iki örneği doğrulayalım:

```python
import networkx as nx

# Mavi, undirected ve weighted network
U = nx.Graph()
U.add_weighted_edges_from([("A", "C", 3), ("A", "B", 1), ("C", "E", 1),
                           ("C", "D", 5), ("B", "E", 3), ("B", "D", 1)])
print(dict(U.degree()))                 # {'A': 2, 'C': 3, 'B': 3, 'E': 2, 'D': 2}
print(dict(U.degree(weight="weight")))  # strength: A=4, C=9, ...
print(nx.density(U))                    # 0.6

# Kırmızı, directed ve weighted network
D = nx.DiGraph()
D.add_weighted_edges_from([(3, 1, 1), (1, 2, 1), (3, 4, 2), (4, 3, 2),
                           (4, 2, 5), (3, 5, 2)])
print(D.in_degree(4), D.out_degree(4))                    # 1 2
print(D.in_degree(4, weight="weight"),
      D.out_degree(4, weight="weight"))                   # 2 7
print(nx.density(D))                                      # 0.3
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Edge ağırlıkları slayttaki figürden okundu.

#### 5.4 Degree distribution

**Degree distribution** $p_k$: Bir network'teki node'ların degree değerlerinin nasıl dağıldığını ifade eder; rastgele seçilen bir node'un degree'sinin $k$ olma olasılığı:

$$
p_k = \frac{N_k}{N}, \qquad \sum_k p_k = 1
$$

Burada $N_k$, degree'si $k$ olan node sayısıdır.

![Küçük örnek network'ün degree histogramı (üst), gerçek bir network'ün lineer ve log-log ölçekte degree distribution'ı ve hub'lar (alt), "Real networks are sparse!" (sağ: adjacency matrisinin büyük kısmı boş)](../../../NetSci/fig/w1_degree_distribution.png)

- Örnek mavi ağda üç node'un degree'si 2 (A, D, E), iki node'un degree'si 3 (B, C).
- O ilk slaytlardaki "havalimanı" analojisini hatırlarsan: Ağda devasa bağlantıya sahip birkaç büyük merkez (**hub**) mi var, yoksa herkesin bağlantı sayısı üç aşağı beş yukarı birbirine yakın mı? İşte bu dağılım bize o ağın yapısal karakterini ve ne tür saldırılara karşı zayıf olabileceğini gösterir (bkz. Week 7 robustness).
- Log-log ölçekte çizildiğinde (figür c) düz bir çizgi, power law'un ve hub'ların işaretidir (Week 5).
- **Real networks are sparse**: Gerçek ağlarda $L \ll L_{\max}$; adjacency matrisinin neredeyse tamamı 0'dır. Bu yüzden pratikte matrisi tam hâlde değil, **sparse** (ör. edge list, adjacency list, CSR) olarak saklarız.

### 6. Paths

#### 6.1 Tanım

Bir **path** (yol), her node'un bir sonrakine bitişik olduğu bir node dizisidir. Uzunluğu $n$ olan bir path, $i_0$ ve $i_n$ node'ları arasında $n+1$ tane node ve $n$ tane link (bağlantı) içeren sıralı bir koleksiyondur:

$$
\{i_0, i_1, i_2, \dots, i_n\}, \qquad P_n = \{(i_0,i_1), (i_1,i_2), \dots, (i_{n-1},i_n)\}
$$

Bunu bir tren yolculuğu gibi düşün; bindiğin duraktan ($i_0$) ineceğin durağa ($i_n$) kadar geçtiğin istasyonlar node'ları, aradaki raylar ise edge'leri temsil eder. Toplamda 5 istasyon (node) geçiyorsan, aralarında 4 tane ray (edge) parçası vardır, yani uzunluk ($n$) 4'tür.

Eğer bu bir **directed network** ise, path sadece okların yönünü takip edebilir. Tek yönlü bir yolda ters yöne girememen gibi düşünebilirsin.

#### 6.2 Number of paths between two nodes (iki node arasındaki path sayısı)

Herhangi iki $i$ ve $j$ node'u arasındaki path sayısı $N_{ij}$ ile gösterilir.

- **Uzunluk $n=1$**: Eğer $i$ ve $j$ arasında doğrudan bir link varsa $A_{ij}=1$ olur, yoksa $A_{ij}=0$ olur. Yani $N_{ij}^{(1)} = A_{ij}$.
- **Uzunluk $n=2$**: Eğer $i$ ve $j$ arasında uzunluğu 2 olan bir path varsa (yani aralarında bir $k$ node'u üzerinden geçiliyorsa) $A_{ik}A_{kj}=1$ olur, aksi hâlde 0'dır. Uzunluğu 2 olan toplam path sayısı:

$$
N_{ij}^{(2)} = \sum_{k=1}^{N} A_{ik}A_{kj} = [A^2]_{ij}
$$

Yani matrisin kendisiyle çarpımı bize 2 adımlık yolları verir.

- **Uzunluk $n$**: Genel olarak, $i$ ve $j$ arasında uzunluğu $n$ olan bir path varsa ilgili $A$ matris elemanlarının çarpımı $A_{ik}A_{kl}\cdots A_{mj}=1$, yoksa 0 olur. Uzunluğu $n$ olan path sayısı:

$$
N_{ij}^{(n)} = [A^n]_{ij}
$$

Bu kural hem directed hem de undirected network'ler için geçerlidir.

Matrisin kuvvetini almak karmaşık gelebilir ama aslında mantığı çok basit. Elimizde kimin kime doğrudan bağlı olduğunu gösteren bir $A$ tablosu (matrisi) olsun. Eğer sen bir arkadaşının arkadaşına (2 adım) ulaşmak istiyorsan, bu tablonun karesini alırsın ($A^2$). Eğer arkadaşının arkadaşının arkadaşına (3 adım) kaç farklı yoldan ulaşabileceğini bulmak istiyorsan tablonun küpünü alırsın ($A^3$). Matrisin kuvveti ($n$), sana kaç adım öteye baktığını söyler; çıkan sonuç da o iki kişi arasında o uzunlukta kaç farklı rota olduğunu gösterir.

Dikkat: $[A^n]_{ij}$ aslında **walk** sayar, yani aynı node'dan veya edge'den birden fazla geçen rotalar da sayılır (ör. $i \to k \to i$ gibi geri dönüşler). Bu yüzden $[A^2]_{ii}$ = node $i$'nin degree'si olur. Self-avoiding path sayısı için bu formül geçerli değildir.

```python
import networkx as nx
import numpy as np

# Slayttaki 5 node'luk örnek: 1-2, 2-3, 2-5, 3-4, 4-5
G = nx.Graph([(1, 2), (2, 3), (2, 5), (3, 4), (4, 5)])
A = nx.to_numpy_array(G, nodelist=[1, 2, 3, 4, 5], dtype=int)

A2 = np.linalg.matrix_power(A, 2)
A3 = np.linalg.matrix_power(A, 3)
print(A2[1, 3])   # node 2 -> node 4 arası uzunluğu 2 olan walk sayısı: 2 (2-3-4 ve 2-5-4)
print(A2[0, 0])   # [A^2]_11 = k_1 = 1
print(A3[0, 3])   # node 1 -> node 4 arası uzunluğu 3 olan walk sayısı: 2
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

#### 6.3 Path çeşitleri

![Shortest path, diameter, average path length, cycle, self-avoiding path, Eulerian path ve Hamiltonian path](../../../NetSci/fig/w1_path_types.png)

| Kavram | Tanım | Benzetme |
|---|---|---|
| **Shortest path** | İki node arasındaki en kısa uzunluğa sahip path; uzunluğuna **distance** $d_{ij}$ denir | Haritada en az sokaktan geçen rota |
| **Diameter** $d_{\max}$ | En uzun en kısa yol (the longest shortest path) | Şehrin birbirine en uzak iki mahallesi arası mesafe |
| **Average path length** $\langle d\rangle$ | Tüm node çiftleri arasındaki en kısa yolların ortalaması | — |
| **Cycle** | Başlangıç ve bitiş node'u aynı olan path | Evden çıkıp dolaşıp eve dönmek |
| **Self-avoiding path** | Kendisiyle asla kesişmeyen; hiçbir node'dan (dolayısıyla edge'den) iki kez geçmeyen path | — |
| **Eulerian path** | Her link'ten (edge'den) tam olarak bir kez geçen path | Kargo aracının her sokağa bir kez girmesi |
| **Hamiltonian path** | Her node'dan tam olarak bir kez geçen path | Uğraman gereken evleri atlamadan ve tekrar etmeden gezmek |

- **Shortest path**: Görselde 1'den 4'e gitmenin en kısa yolu 3 adımdır ($l_{1\to 4}=3$; hem 1-2-3-4 hem 1-2-5-4), 1'den 5'e ise 2 adım ($l_{1\to 5}=2$).
- **Diameter**: Ağdaki birbirine en uzak iki node'u bulursun, aralarındaki en kısa mesafe o ağın çapıdır. Görselde $d_{\max} = l_{1\to4} = 3$.
- **Average path length**: Undirected bir ağda

$$
\langle d\rangle = \frac{2}{N(N-1)} \sum_{i<j} d_{ij}
$$

Görselde 5 node için $\binom{5}{2}=10$ çift var; mesafeler $1+2+3+2+1+2+1+1+2+1 = 16$, ortalama $16/10 = 1.6$.
- **Eulerian path** ile **Hamiltonian path** farkı: Euler'de **edge**'ler, Hamilton'da **node**'lar tam bir kez ziyaret edilir. Euler path'in var olup olmadığı degree'lere bakarak polinom zamanda bulunur; Hamilton path problemi ise **NP-complete**'tir.

NetworkX'te:

```python
>>> G = nx.path_graph(5)
>>> print(nx.shortest_path(G, source=0, target=4))
[0, 1, 2, 3, 4]
>>> p = nx.shortest_path(G, source=0)  # target not specified
>>> p[3]  # shortest path from source=0 to target=3
[0, 1, 2, 3]
```

> Kaynak: [shortest_path — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.generic.shortest_path.html) — NetworkX, `networkx/algorithms/shortest_paths/generic.py`, Examples bölümünün ilk kısmı ([GitHub permalink](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/shortest_paths/generic.py#L106-L120))

```python
>>> G = nx.path_graph(5)
>>> nx.average_shortest_path_length(G)
2.0
```

> Kaynak: [average_shortest_path_length — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.generic.average_shortest_path_length.html) — NetworkX 3.7, Examples bölümü

```python
>>> G = nx.Graph([(1, 2), (1, 3), (1, 4), (3, 4), (3, 5), (4, 5)])
>>> nx.diameter(G)
3
```

> Kaynak: [diameter — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.distance_measures.diameter.html) — NetworkX, `networkx/algorithms/distance_measures.py`, Examples bölümü ([GitHub permalink](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/distance_measures.py#L408-L413))

### 7. Connectivity of undirected graphs

- **Connected (undirected) graph**: Herhangi iki vertex (node), bir path ile birbirine bağlanabilir. Tıpkı her adasına yollarla gidilebilen bir ada ülkesi gibi.
- **Disconnected graph**: İki veya daha fazla **connected component**'ten oluşur. Aralarında bağlantı olmayan kopuk ada grupları gibidir.
- **Bridge**: Silersek graph'ı disconnected hâle getiren edge'dir. İki yakayı bağlayan tek köprünün yıkılması gibi düşün.
- **Largest component**: Ağdaki en büyük bağlı gruba **giant component** denir. Hiçbir node'a bağlı olmayan tekil (degree'si 0) node'lara **isolates** denir.

Birden fazla component'i olan bir network'ün adjacency matrisi **block-diagonal** formda yazılabilir (node'ları component'lerine göre sıralarsan). Böylece sıfırdan farklı (nonzero) elemanlar sadece köşegendeki karelere hapsolur, diğer tüm elemanlar sıfırdır. Bunu, sadece kendi içlerinde konuşan arkadaş gruplarının matrisi gibi düşün; sayılar sadece o grubun bloğunda yoğunlaşır, dışarıyla iletişim sıfırdır.

$$
A = \begin{pmatrix} A_1 & 0 \\ 0 & A_2 \end{pmatrix}
$$

```python
>>> G = nx.barbell_graph(10, 0)
>>> list(nx.bridges(G))
[(9, 10)]
```

> Kaynak: [bridges — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.bridges.bridges.html) — NetworkX, `networkx/algorithms/bridges.py`, Examples bölümü ("The barbell graph with parameter zero has a single bridge")

### 8. Connectivity of directed graphs

- **Strongly connected directed graph**: Her node'dan diğer tüm node'lara giden ve dönen bir path vardır (örneğin A→B path'i ve B→A path'i).
- **Weakly connected directed graph**: Edge'lerin yönlerini görmezden gelirsek ağ connected sayılır. Haritada yollar bağlı görünür ama tek yön kuralları yüzünden her yere gidip dönemeyebilirsin.
- **Strongly connected components (SCC)** belirlenebilir, ancak her node bir SCC'nin (büyük olanın) parçası olmak zorunda değildir.
- **In-component**: SCC'ye ulaşabilen (ama SCC'den ulaşılamayan) node'lardır. Merkeze giden ama dönüşü olmayan tek yönlü yol gibi.
- **Out-component**: SCC'den ulaşılabilen (ama SCC'ye ulaşamayan) node'lardır. Merkezden gidilen ama geri dönülemeyen yerler gibi.

Bu yapı, Web'in meşhur **bow-tie** (papyon) yapısıdır: ortada dev bir SCC, solunda IN, sağında OUT (Broder et al., 2000).

```python
>>> G = nx.cycle_graph(4, create_using=nx.DiGraph())
>>> nx.add_cycle(G, [10, 11, 12])
>>> [
...     len(c)
...     for c in sorted(nx.strongly_connected_components(G), key=len, reverse=True)
... ]
[4, 3]
```

> Kaynak: [strongly_connected_components — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.strongly_connected_components.html) — NetworkX, `networkx/algorithms/components/strongly_connected.py`, Examples bölümü ([GitHub permalink](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/components/strongly_connected.py#L36-L52))

### Sık yapılan hatalar / sınav tuzakları

- **Euler path vs. Hamilton path**: Euler edge'leri, Hamilton node'ları bir kez gezer. "Her köprüden bir kez" = Euler.
- **Euler koşulu**: 0 odd degree node → Euler circuit; tam 2 odd degree node → Euler path (o iki node'da başlar/biter); 2'den fazla → yok. Ve hepsinde graph'ın (edge'li kısmının) **connected** olması şart. Isolated node bile `has_eulerian_path`'i `False` yapar.
- **Density paydası**: Undirected'ta $N(N-1)/2$, directed'ta $N(N-1)$. Directed bir ağda karşılıklı ok (3↔4) iki edge sayılır.
- **Degree toplamı**: $\sum_i k_i = 2L$; $\langle k\rangle = 2L/N$ (directed'ta $\langle k^{\text{in}}\rangle=\langle k^{\text{out}}\rangle = L/N$).
- **$[A^n]_{ij}$ walk sayar**, path değil; tekrar eden node'lar da sayılır.
- **Diameter** "en uzun path" değil, en uzun **shortest** path'tir. Disconnected graph'ta diameter ve average path length tanımsızdır (sonsuz); NetworkX hata verir, component bazında hesaplanır.
- **Weakly vs. strongly connected**: Weak = yönler yok sayılınca bağlı; strong = her yönde path var.
- **Strength ≠ degree**: Weighted ağda degree bağlantı sayısı, strength ağırlıkların toplamı.

### Endüstride

- **Graph kütüphaneleri**: Küçük/orta ağlar için NetworkX (Python, öğrenmesi kolay), büyük ağlar için igraph, graph-tool, NetworKit (C/C++ çekirdekli); dağıtık ortamda Spark GraphFrames.
- **Graph veritabanları**: Neo4j (Cypher), Amazon Neptune, TigerGraph. Shortest path, connected component gibi sorgular hazır gelir.
- **Representation learning**: PyTorch Geometric ve DGL kütüphanelerinde Node2Vec, GraphSAGE, GCN, GAT hazırdır. Pinterest'in PinSage'i GraphSAGE'in endüstriyel bir uyarlamasıdır (öneri sistemi). Fraud detection, recommendation, knowledge graph completion tipik downstream task'lerdir.
- **Data engineering'de graph**: Lineage (veri soy ağacı) graph'ları directed acyclic graph'tır (DAG); Airflow/dbt bağımlılıkları da öyle. Entity resolution'da eşleşme graph'ının connected component'leri aynı varlığı verir.
- **Sparse saklama**: Gerçek ağlar sparse olduğu için adjacency matrix yerine edge list (Parquet tablosu: `src, dst, weight`) veya CSR formatı kullanılır; `scipy.sparse` ve `nx.to_scipy_sparse_array` bu iş içindir.

### Kaynaklar

- Barabási, A.-L. (2016). *Network Science*, Chapter 1: Introduction; Chapter 2: Graph Theory. Cambridge University Press. Açık erişim: <http://networksciencebook.com/chapter/1>, <http://networksciencebook.com/chapter/2>
- Euler, L. (1741). Solutio problematis ad geometriam situs pertinentis. *Commentarii academiae scientiarum Petropolitanae*, 8, 128–140. (Euler Archive, E53: <https://scholarlycommons.pacific.edu/euler-works/53/>)
- Mikolov, T., Chen, K., Corrado, G., & Dean, J. (2013). Efficient estimation of word representations in vector space. arXiv: <https://arxiv.org/abs/1301.3781>
- Grover, A., & Leskovec, J. (2016). node2vec: Scalable feature learning for networks. *KDD 2016*. arXiv: <https://arxiv.org/abs/1607.00653>; resmî kod: <https://github.com/aditya-grover/node2vec>
- Hamilton, W. L., Ying, R., & Leskovec, J. (2017). Inductive representation learning on large graphs (GraphSAGE). *NeurIPS 2017*. arXiv: <https://arxiv.org/abs/1706.02216>
- Broder, A., et al. (2000). Graph structure in the Web. *Computer Networks*, 33(1–6), 309–320. <https://doi.org/10.1016/S1389-1286(00)00083-9>
- NetworkX documentation: <https://networkx.org/documentation/stable/>
- PyTorch Geometric, `examples/node2vec.py`: <https://github.com/pyg-team/pytorch_geometric/blob/master/examples/node2vec.py>
