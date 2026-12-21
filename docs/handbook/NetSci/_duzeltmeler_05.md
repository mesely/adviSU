# Düzeltmeler — 05_week5_power_laws_scale_free.md

- [Week 5 / Protein ağı] Notta: "k=50 ve k'=13 olan iki popüler node'un bağlanma ihtimali yüzde 15 (0.15) ... k=2 ve k'=1 ... on binde 4 (0.0004)" → Doğrusu: "Slayttaki N=1,458, L=1,746 ile p = 50·13/(2·1746) ≈ 0.19 ve p_{2,1} = 2/3492 ≈ 0.0006; kitaptaki versiyon (N=1,870, L=2,277, k=56, k'=13) 0.16 ve 0.0004 verir" (p_kk' = kk'/2L ile yeniden hesaplandı; Barabási Ch. 7.1).
- [Week 5 / e_jk bağımsız eleman] Notta/slaytta: "k_max(k_max−1)/2 − 1 − k_max" → Metinde: "kısıtlamalardan sonra yaklaşık k_max(k_max−1)/2 ≈ k_max²/2" (simetrik k_max×k_max matrisin k_max(k_max+1)/2 elemanı vardır, k_max marjinal kısıt düşülünce k_max(k_max−1)/2 kalır; normalizasyon marjinallerden zaten çıkar. Barabási Ch. 7.2: "approximately k_max²/2 independent variables").
- [Week 5 / Cumulative integral] Notta/slaytta: "integral c·x^(−α) = (c/(1−α))·x^(−(α−1))" → Doğrusu: "Bu belirsiz integraldir; kümülatif dağılım P(X≥x) = ∫_x^∞ c x'^(−α) dx' = (c/(α−1))·x^(−(α−1))" (işaret düzeltmesi; Newman 2005 Eq. 7).
- [Week 5 / Network üsleri] Notta: "Alfa değerlerinin neredeyse hepsinin 2 ile 3 arasına sıkışmış olması da bu hub tasarımının değişmez bir doğa kanunu olduğunu kanıtlıyor" → Doğrusu: "Çoğu 2–3 arasında ama istisnalar var (email 1.5, cinsel temas 3.2) ve evrensellik tartışmalı" (aynı slayttaki tablo; Broido & Clauset 2019).
- [Week 5 / Power law örnekleri] Notta: "hayvanların metabolizma hızları veya kalp atış hızlarının yaşam sürelerine oranı" power law dağılımı listesinde → Doğrusu: "bunlar dağılım değil, allometrik ölçekleme yasalarıdır (metabolizma hızı ∝ kütle^{3/4})" (Kleiber yasası; metinde ayrı belirtildi).
- [Week 5 / k_max] Notta: "kmax ... o network'ün içindeki toplam node sayısına (N) doğrudan bağlıdır" → Netleştirildi: "polinom olarak, N^{1/(γ−1)} ile" (Barabási Eq. 4.18).
- [Week 5 / WWW] Notta: "Google veya Wikipedia gibi devasa trilyonlarca linki olan birkaç dev hub" → "devasa sayıda link alan" (trilyon sayısı doğrulanamadı, abartı; yumuşatıldı).
- [Week 5 / Barabási–Clauset] Eksik bağlam eklendi: Barabási'nin itirazı, Broido–Clauset tablosunda ağların yaklaşık yarısının exponential cutoff'lu power law'u tercih etmesine dayanıyor; topluluğun genel değerlendirmesi (Holme 2019) eklendi.

Emin olunamadı:
- [Week 5 / Mobil arama ağı] Slayttaki "N = 4.6 milyon, γ = 8.4" değeri kaynakta doğrulanamadı (Barabási Ch. 4 tablosunda bu değer yok); olduğu gibi bırakıldı.
- [Week 5 / WWW 3 milyar döküman] Slayttaki tarihsel sayı; dönemi belirtilerek bırakıldı.
