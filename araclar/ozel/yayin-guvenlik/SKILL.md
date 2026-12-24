---
name: yayin-guvenlik
description: Web uygulaması ya da siteyi yayına almadan önce 25 maddelik güvenlik kontrolü yapar. "yayına çıkmadan kontrol et", "uygulamam güvenli mi", "vibe coding güvenlik" isteklerinde kullan.
---

# Yayın öncesi güvenlik

Yalnızca kullanıcıya ait projede çalış. Önce **rapor** ver (madde · durum · kanıt `dosya:satır` · etki · düzeltme). Düzeltmeleri tek tek onayla, her birinden sonra yeniden test et. Uygulanmayan maddeyi "ilgisiz", bakılamayanı "doğrulanamadı" yaz. Bulduğun gizli değeri ekrana yazma.

**Kimlik ve oturum:** sunucu tarafı kimlik doğrulama · şifreler Argon2id/bcrypt · çerezler Secure+HttpOnly+SameSite · CSRF jetonu · süreli, tek kullanımlık şifre sıfırlama · admin yollarında her istekte rol kontrolü
**Veri:** kullanıcı yalnız kendi kaydını görür (RLS/sahiplik) · parametreli sorgu · sunucuda form doğrulama · XSS'e karşı çıktı kodlama · dosya yüklemede gerçek tür ve boyut · fiyatı sunucudan al, webhook imzasını doğrula
**Gizli bilgi:** anahtarlar yalnız sunucuda · `PUBLIC_`/`NEXT_PUBLIC_` sızıntısı · git geçmişi taraması · sızan anahtarı önce iptal et · `.env`, yedek ve `.git` yayında olmasın
**Ağ ve işletim:** HTTPS zorunlu · dar CORS listesi · CSP/HSTS/X-Frame-Options · istek sınırı (429) · debug kapalı · şüpheli giriş kaydı · `npm audit`/`pip-audit` · kullanılmayan paketi kaldır
