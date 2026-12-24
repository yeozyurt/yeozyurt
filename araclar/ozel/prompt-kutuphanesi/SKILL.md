---
name: prompt-kutuphanesi
description: Claude Code için hazır prompt bulur ve kullanıcının işine Türkçe uyarlar. "bu iş için nasıl prompt yazayım", "hazır prompt", "prompt kütüphanesi" isteklerinde kullan.
argument-hint: "[yapmak istediğin iş]"
---

# Prompt kütüphanesi

Anthropic'in güncel listesini çek: `curl -sSL https://code.claude.com/docs/en/prompt-library.md`. İşe en yakın 1-3 promptu seç, dosya adı ve hedefleri kullanıcınınkiyle değiştir, Türkçe ver. Erişim yoksa aşağıdaki kalıplarla yaz.

Altı kalıp: sonucu tarif et · kontrol yolu ver · referans dosya göster · ölçülebilir hedef koy · malzemeyi `@dosya` ile ekle · çıktı biçimini söyle.

Hazır örnekler:
- **Tablo:** `@liste.xlsx dosyasını oku. Yinelenen ve eksik satırları ayrı say, toplamları kaynakla karşılaştırıp doğrula, sonucu kısa tablo ver. Dosyayı değiştirme.`
- **Taslak:** `ornekler/ klasöründeki yapıyı ve tonu kullanarak @notlar.md için taslak yaz. Notlarda olmayan tarih ve fiyatı "Onay bekliyor" diye işaretle.`
- **Yayın öncesi:** `@metin.md içindeki dayanaksız sayı ve iddiaları bul, cümleyi ve düzeltmeyi yaz. Dosyayı değiştirme.`
- **Büyük değişiklik:** `Önce plan çıkar ve değişecek dosyaları listele; ben onaylamadan düzenleme.`

Aynı iş ikinci kez isteniyorsa skill'e çevirmeyi öner (`skill-creator`).
