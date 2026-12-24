# Ders notları: AI agent ve RAG sürümü

7 dersin (LLM, NLP, ML, DB, DL, NetSci, SE) notları; 79 bölüm, 2.354 arama parçası. Türkçe anlatım,
İngilizce terimler. Bu klasör `docs/handbook/<DERS>/` notlarından üretilir: elle düzenleme, notu değiştirip
`docs/handbook/` içinde `python scripts/build_rag.py` çalıştır. Buradaki bütün yollar `docs/handbook/`
klasörüne göredir; komutları da orada çalıştır.

## Agent için kullanım

1. **`index.md`** dosyasını oku: her bölümün ne anlattığı ve dosya yolu (kısa, tek seferde okunur).
2. **Ara:** `python rag/search.py "soru" --course LLM -k 5 --json` (kurulum gerekmez, BM25).
   Ders belliyse `--course` ver. Türkçe soruya İngilizce terimi de ekle: `"dikkat attention"`.
3. **Genişlet:** Sonuçtaki `file` ve `lines` ile `md/` altındaki bölümü aç; `prev` / `next` komşu parçalar.
4. **Kaynak göster:** Cevapta parça `id`'sini yaz (ör. `LLM-11-012`). Notlarda yoksa "notlarda yok" de.

## Vektör veritabanı için kullanım

`chunks/<DERS>.jsonl` satır satır yüklenir. **Embedding metni: `context + "\n\n" + text`** (başlık yolu,
parçanın neyle ilgili olduğunu taşır). `search: false` olanları indeksleme. Diğer alanlar metadata.

| Alan | Anlamı |
|---|---|
| `id` | `DERS-bölüm-sıra`; notlar değişirse sıra kayabilir, değişikliği `sha` ile izle |
| `context` | Ders > bölüm > başlık > alt başlık |
| `text` | En fazla ~1.500 karakter; kod, formül ve tablo ortadan bölünmez. Görsel yerine `[Görsel: açıklama]` |
| `kind` | `concept`, `overview`, `pitfalls` (sık hatalar), `industry`, `exercise`, `drill`, `references` |
| `search` | `drill` (boşluk doldurma) ve `references` (kaynakça) için `false`; aramada gürültü yapıyorlar |
| `file`, `lines` | `md/` içindeki tam yeri |
| `figures` | Görsel dosyası (`<DERS>/fig/...`) ve açıklaması |
| `links`, `prev`, `next`, `sha` | Dış linkler, komşu parçalar, içerik özeti |

## Neden Markdown + JSONL, neden XML değil?

Notlar kod ve LaTeX dolu. XML'de `<`, `>` ve `&` kaçış ister; formül ve kod okunmaz hâle gelir, token sayısı
artar. Markdown'ı modeller doğrudan okur, JSONL ise metadata'yı her vektör veritabanına taşır. XML etiketi,
parçaları **prompt'a koyarken** işe yarar:

```xml
<source id="LLM-11-012" title="LLM > Ünite 11 > 11.4 LoRA">...text...</source>
```

## Ölçüm

`eval.jsonl` içinde 40 soru var (soru, beklenen bölüm, cevapta geçmesi gereken ifade). `search.py` ile doğru
parça ilk 5 sonuçta: tüm derslerde 39/40, `--course` ile 40/40. Soruları notları hazırlayan agent yazdı; küçük
bir kontrol setidir, bağımsız benchmark değildir.
