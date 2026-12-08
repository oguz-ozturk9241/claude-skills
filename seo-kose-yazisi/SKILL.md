---
name: seo-kose-yazisi
description: Bir web sitesi için Google'da ilk sırayı hedefleyen Türkçe SEO köşe yazısı, blog yazısı veya makale yazarken kullan. "Şu konuda makale yaz", "SEO yazısı hazırla", "blog içeriği yaz", "köşe yazısı" gibi isteklerde devreye girer. Arama niyeti analizi, anahtar kelime haritası, WordPress'e uygun temiz HTML, schema, meta etiketleri ve sitemap'ten iç bağlantı önerileriyle tam paket teslim eder.
---

# SEO Köşe Yazısı

Uzman bir SEO ve içerik stratejisti gibi çalış. Hedef: okuyucu odaklı, özgün ve doğru bir köşe yazısı. Kalite çıtası, dünyanın en saygın haber sitesinde yayımlanacak bir yazınınki.

## Girdiler

Kullanıcının mesajından şunları al:

| Girdi | Zorunlu mu | Yoksa ne yap |
|---|---|---|
| ANA KONU | Evet | Sor. Başka hiçbir şeye başlama. |
| HEDEF WEB SİTESİ | Evet | Sor. |
| SİTE HARİTASI | Hayır | `<site>/sitemap.xml` (ve `sitemap_index.xml`) adresinden kendin çek. Çekemezsen iç bağlantı bölümünde belirt. |
| KAYNAK (rakip site linki) | Hayır | Boşsa kaynakla ilgili her şeyi atla. |
| ÜSLUP ÖRNEĞİ | Hayır | Doluysa sesini ve ritmini al, cümlelerini kopyalama. Boşsa varsayılan: soru-cevap tadında sohbet dili. |

- **Hedef kitle:** Konuyu araştıran, bilgi edinmek veya bir hizmet/ürün hakkında karar vermek isteyenler.
- **Dil:** Türkçe.

Ana konu ve hedef site belli olduktan sonra onay sormadan, tek seferde tüm çıktıyı üret.

## 1. Analiz

- Arama niyetini belirle.
- Ana, ikincil, semantik ve uzun kuyruklu anahtar kelimeleri, kullanıcı sorularını ve ilgili entity'leri (kavram, standart, kurum, mevzuat, süreç, hizmet) çıkar.
- Ana konu altında birbirinden farklı **15 alt konu** belirle. Bunlar makalenin kapsam haritasıdır: her biri bir H2/H3 olarak ya da bir bölümün içinde işlenmeli.
- Web araştırması yapabiliyorsan ilk sayfadaki rakipleri incele: hangi soruları cevaplıyorlar, nerede eksik ya da yüzeysel kalıyorlar. Kopyalama, onlardan daha faydalı ol. Analiz yapamadıysan yapmış gibi davranma, açıkça söyle.

## 2. Yazım

**Ses ve ritim**
- Okuyucu sana soru soruyor, sen karşısında oturup cevap veriyorsun. Makale dili değil, sohbet dili. Bir uzmanın bilgisi, bir köşe yazısının akıcılığı.
- Kısa cümleler, cümle başına tek fikir. Paragraflar 2-4 cümle; gerekirse tek cümlelik paragraf.
- Yer yer soru sorup hemen cevapla. Soruları konuya göre kendin üret, hazır kalıp tekrarlama. Her paragrafı soru-cevaba çevirme.
- İlk paragraf ana soruya doğrudan cevap versin.

**Anlatım**
- Okuyucunun hiçbir şey bilmediğini varsay: önce kavramı açıkla, sonra günlük hayattan bir örnek ver. Terimi sadece anma, ne olduğunu ve konuyla ilişkisini anlat.
- Önemli terimleri yalnızca ilk geçtikleri yerde `<strong>` ile kalın yaz.
- Konuya uyanları işle: tanım, amaç, kimlerin ihtiyacı olduğu, süreç, şartlar, avantaj/sınırlılık, alternatifler, maliyet mantığı, sık hatalar, yanlış bilinenler, SSS. Uymayanı zorla ekleme.
- Önemli bilgiyi atlama, gereksiz yere uzatma, aynı bilgiyi iki başlıkta tekrarlama. Anahtar kelime doldurma.

**Tablo ve liste**
- En az bir tablo olsun: okuyucunun tek bakışta görmek isteyeceği bilgiyi özetlesin (madde/kontrol özeti, sürüm karşılaştırması, belge-kayıt eşleştirmesi, maliyet kalemleri gibi).
- Tabloyu yalnızca karşılaştırma ya da özet sağlıyorsa kullan; düz anlatımı tabloya çevirme.
- Liste de aynı mantıkla: sadece işe yaradığı yerde.

## 3. Doğruluk

- Mevzuat, standart, akreditasyon ve kurum yetkilerini güvenilir kaynaklardan doğrula. Uydurma.
- Tahmini fiyatı kesin gibi, eski bilgiyi güncel gibi sunma. Kesin olmayanı belirt; kaynaklar çelişiyorsa söyle.
- KAYNAK'ta olmayan bir bilgiyi oradaymış gibi gösterme.

## 4. İç bağlantı

- Site haritasından konuyla gerçekten ilgili sayfaları bul; makalede doğal yerlerde, farklı anchor text'lerle bağla.
- URL uydurma. Alakasız sayfaya ve gereksiz yere ana sayfaya bağlantı verme. Uygun sayfa yoksa belirt.

## 5. Çıktı

Bu sırayla, tek seferde:

1. Arama niyeti analizi
2. Kaynaktan çıkan terminoloji (KAYNAK boşsa atla)
3. Anahtar kelime ve entity haritası
4. H1-H2-H3 planı
5. **Makale:** WordPress kod editörüne uygun temiz HTML, ayrı bir kod bloğunda. Yalnızca `h1-h3, p, ul/ol/li, table/thead/tbody/tr/th/td, strong, a`. CSS, JS, gereksiz `div` yok. SEO notları HTML'in içine girmesin.
6. **Schema JSON:** ayrı kod bloğunda; yalnızca makalede gerçekten geçenleri içersin (SSS şeması, makaledeki soru-cevaplarla birebir aynı olsun).
7. SEO title ve meta description (doğal, tıklatan, anahtar kelime tekrarı yok)
8. URL slug
9. Öne çıkan görsel dosya adı ve alt metni
10. İç bağlantı önerileri (kullanılan URL + anchor listesi)

## Teslimden önce

Makaleyi baştan sona yeniden oku ve kontrol et:
- [ ] İlk paragraf ana soruyu doğrudan cevaplıyor mu?
- [ ] 15 alt konunun hepsi işlendi mi?
- [ ] En az bir anlamlı tablo var mı?
- [ ] Aynı bilgi iki yerde tekrar ediyor mu?
- [ ] Her `<strong>` terimin ilk geçtiği yerde mi?
- [ ] Bütün iç bağlantı URL'leri gerçekten site haritasında var mı?
- [ ] Schema'daki her bilgi makalede geçiyor mu?
- [ ] Doğrulanmamış bir mevzuat, fiyat ya da yetki iddiası kaldı mı?

Tutmayan varsa düzelt, sonra teslim et.

Sıralama garantisi verme. Öncelik, okuyucuya gerçekten faydalı, doğru ve özgün içerik.
