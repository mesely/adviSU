# Düzeltmeler — 03_week3_random_networks_centrality.md

- [Week 3 / Distances in random graphs] Notta: "Sen merkezdesin (d=1, yani mesafe 1 değil, başlangıç noktası gibisin)" → Doğrusu: "Merkezdeki node d=0'dadır; d=1'de ⟨k⟩ node vardır" (geometrik serideki ilk terim 1 = merkezin kendisi; Barabási Ch. 3.8).
- [Week 3 / Binomial vs Poisson] Slaytta/notta: binomial genişlik "σ_k = p(1−p)(N−1)" → Doğrusu: "σ_k² = p(1−p)(N−1), yani σ_k = [p(1−p)(N−1)]^{1/2}" (aynı slaydın önceki sayfasında da σ_k² olarak veriliyor; Barabási Eq. 3.8).
- [Week 3 / Three, four or six degrees] Notta: "gerçek hayattaki deneylerde bu rakamın dünya çapında 5 ila 6 aracı ... ABD'de 4 aracı civarı" → Doğrusu: "Milgram (1967): zincirler ~5–6 aracı (≈6 adım); Facebook (Backstrom et al., 2012): ortalama mesafe dünya çapında ≈4.74, ABD'de ≈4.3" (figürün alt grafiği Facebook mesafe dağılımıdır, aracı sayısı değil; arXiv:1111.4570).
- [Week 3 / Betweenness] Notta: "normalize etmek için (N−1)(N−2)'ye böleriz" → Doğrusu: "Directed graph'ta (N−1)(N−2), undirected graph'ta (N−1)(N−2)/2" (NetworkX betweenness_centrality dokümanı, normalization açıklaması).
- [Week 3 / Closeness] Notta/slaytta: "Normalized closeness C'(x) = C(x) / (N − 1)" → Doğrusu: "C'(x) = (N − 1)·C(x) = (N − 1)/Σ d(y,x)" (bölmek değeri küçültür; doğru normalizasyon ortalama mesafenin tersidir. NetworkX closeness_centrality Notes: C(u) = (n−1)/Σ d(v,u); Newman 2018 §7.1.6).
- [Week 3 / Closeness örneği] Notta: "high degree ama low closeness: C node'u veya I'nın hemen çevresindeki node'lar" → Doğrusu: "O (ve F): degree 3, closeness ≈0.35/0.33; C ise I'ya doğrudan bağlı olduğu için closeness ≈0.43 ile görece yüksek" (figürdeki graph NetworkX ile yeniden kurulup hesaplandı).
- [Week 3 / Eigenvector] Notta: "ortaya çıkan en büyük eigenvalue, kimin en nüfuzlu kişi olduğunu kanıtlar" → Doğrusu: "En büyük eigenvalue'ya karşılık gelen eigenvector'ün elemanları node'ların centrality'sini verir; eigenvalue tek bir sayıdır" (Newman 2018 §7.1.2).
- [Week 3 / PageRank] Notta: "PageRank ... bu suni şişirmeleri yok sayar" → Doğrusu: "Link farm'ların etkisini büyük ölçüde azaltır ama tamamen bağışık değildir" (link spam literatürü; Gyöngyi & Garcia-Molina 2005 "Link spam alliances"). Metinde yumuşatıldı.
- [Week 3 / Betweenness karmaşıklığı] Eksik bilgi tamamlandı: pratikte betweenness için Brandes (2001) algoritması kullanılır, O(VE) / O(VE + V² log V); Floyd–Warshall gerekmez (NetworkX betweenness.py referansları).

Emin olunamadı:
- [Week 3 / Binomial oranı] Slayttaki "σ_k/⟨k⟩ ≈ 1/(N−1)^{1/2}" yaklaşımı p sabitken geçerli; sabit ⟨k⟩'li sparse ağlarda ≈ ⟨k⟩^{−1/2}. Kitapta da (Barabási Eq. 3.8) böyle yazıldığı için düzeltme sayılmadı, metne not olarak eklendi.
