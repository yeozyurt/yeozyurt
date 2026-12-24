---
name: arac-katalogu
description: Bir iş için hangi Claude Code aracının, eklentisinin, MCP'sinin veya ayarının uygun olduğunu söyler; token ve maliyet düşürme seçeneklerini de kapsar. "bunun için eklenti var mı", "hangi araç", "limitim çabuk doluyor" isteklerinde kullan.
argument-hint: "[iş]"
---

# Araç kataloğu

Önce kurulu skill'lerde çöz. Yetmezse `references/katalog.md` içinde anahtar kelimeyle ara (tamamını okuma), en fazla iki araç öner, gereken hesap/anahtar/donanımı söyle. Kurmadan önce `skill-guvenlik-kontrolu` uygula.

## Token ve maliyet
- Bitince `/clear`; işi `devir` ile taşı. `/usage` ile ölç.
- Rutin iş: ana model Sonnet + `/advisor opus`. Yalnız planı pahalı modele bırakmak için `opusplan`.
- Çok dosyalı depo: `graphify update .` sonra `graphify query "soru"`. Birkaç dosyalık projede gereksiz.
- Uzun PDF/Word/Excel, yalnız metin gerekiyorsa: `markitdown dosya.pdf -o dosya.md`. Tablo ve görsel önemliyse aslını oku.
- Kullanılmayan eklenti ve MCP'yi kapat; her birinin açıklaması bağlama girer.
- Uzun komut çıktısı: `rtk <komut>` (kuruluysa).
