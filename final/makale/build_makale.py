# Ders raporundan TR Dizin dergi makalesi formatında tam metin üretir.
# Kullanım: python build_makale.py <rapor.docx> <şekil_klasörü> <çıktı.docx>
import sys

import docx
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, Inches

SRC, IMG, OUT = sys.argv[1:4]
src = docx.Document(SRC)
P = [p.text.strip() for p in src.paragraphs]
T = [[[c.text for c in r.cells] for r in t.rows] for t in src.tables]
FONT = "Times New Roman"

FIX = [("Bölüm 6.5", "Bölüm 4.5"), ("Bölüm 5.5'te", "Bölüm 3.8'de"),
       (" Kodlar rapora ek olarak ZIP dosyasında teslim edilmiştir.", "")]


def fx(s):
    for a, b in FIX:
        s = s.replace(a, b)
    return s


doc = Document()
st = doc.styles["Normal"]
st.font.name = FONT; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
pf = st.paragraph_format; pf.space_before = Pt(0); pf.space_after = Pt(6); pf.line_spacing = 1.15
s0 = doc.sections[0]
s0.page_width, s0.page_height = Cm(21), Cm(29.7)
s0.top_margin = s0.bottom_margin = s0.left_margin = s0.right_margin = Cm(2.5)


def run(p, t, b=False, i=False, size=None):
    r = p.add_run(t); r.bold = b; r.italic = i; r.font.name = FONT
    if size: r.font.size = Pt(size)
    return r


def para(t="", align=AL.JUSTIFY, size=None, b=False, i=False, after=6, before=0):
    p = doc.add_paragraph(); p.alignment = align
    p.paragraph_format.space_after = Pt(after); p.paragraph_format.space_before = Pt(before)
    if t: run(p, t, b=b, i=i, size=size)
    return p


def rich(parts, size=None, after=6, align=AL.JUSTIFY):
    p = para(align=align, after=after)
    for t, f in parts:
        run(p, t, b="b" in f, i="i" in f, size=size)
    return p


def h(t, lvl=1):
    p = para(align=AL.LEFT, before=12 if lvl == 1 else 6, after=6)
    run(p, t, b=True, i=(lvl == 2), size=12 if lvl == 1 else 11)
    p.paragraph_format.keep_with_next = True


def bullet(t):
    p = para(t)
    p.paragraph_format.left_indent = Cm(0.63); p.paragraph_format.first_line_indent = Cm(-0.63)
    p.runs[0].text = "•\t" + t


def caption(t, above=True):
    no, _, rest = t.partition(". ")
    p = para(align=AL.CENTER if above else AL.JUSTIFY, size=10, after=4 if above else 10, before=6 if above else 0)
    run(p, no + ". ", b=True, size=10); run(p, rest, size=10)
    if above: p.paragraph_format.keep_with_next = True


def table(k, cap, first_w=6.0):
    caption(fx(cap))
    rows = T[k]; n = len(rows[0])
    t = doc.add_table(rows=len(rows), cols=n); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    other = (16.0 - first_w) / (n - 1)
    for ri, r in enumerate(rows):
        for ci, v in enumerate(r):
            c = t.cell(ri, ci); c.width = Cm(first_w if ci == 0 else other)
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
            p.alignment = AL.LEFT if ci == 0 else AL.CENTER
            run(p, v, b=(ri == 0), size=9.5)
            if ri < len(rows) - 1: p.paragraph_format.keep_with_next = True
    para(after=4)


def figure(fn, w, cap):
    p = para(align=AL.CENTER, after=2, before=6)
    p.add_run().add_picture(f"{IMG}/{fn}", width=Inches(w)); p.paragraph_format.keep_with_next = True
    caption(cap, above=False)


# ======================= BAŞLIK SAYFASI =======================
para("Araştırma Makalesi / Research Article", align=AL.LEFT, i=True, size=10)
para("Gürültülü Fabrika Ortamında Pompa Seslerinden Önceden Eğitilmiş Ses Temsilleriyle Gözetimsiz Anomali Tespiti",
     align=AL.CENTER, b=True, size=14, after=4)
para("Unsupervised Anomaly Detection of Pump Sounds in Noisy Factory Environments Using Pre-trained Audio "
     "Representations", align=AL.CENTER, b=True, i=True, size=12, after=12)
para("Rümeysa Betül ÖZYURT¹", align=AL.CENTER, b=True, after=2)
para("¹ İstanbul Ticaret Üniversitesi, Lisansüstü Eğitim Enstitüsü, Bilgisayar Mühendisliği Tezli Yüksek Lisans "
     "Programı, İstanbul, Türkiye", align=AL.CENTER, i=True, size=10, after=2)
para("ORCID: [0000-0000-0000-0000]   ·   E-posta: [yazar e-postası]   ·   Sorumlu yazar: R. B. Özyurt",
     align=AL.CENTER, size=10, after=12)

# ======================= ÖZ =======================
h("Öz")
para("Endüstriyel makinelerde arıza kayıtları seyrek olduğundan anomali dedektörlerinin yalnızca sağlıklı çalışma "
     "sesleriyle kurulması gerekir. Bu çalışmada MIMII veri setinin pompa kayıtları üzerinde, AudioSet ile önceden "
     "eğitilmiş Audio Spectrogram Transformer (AST) modelinin dondurulmuş katman temsilleri +6, 0 ve −6 dB "
     "sinyal-gürültü oranında gözetimsiz anomali tespiti için incelenmiştir. Anomali skoru, yalnızca normal "
     "kayıtlardan kurulan Mahalanobis ve en yakın komşu uzaklığıyla hesaplanmıştır. Dört pompa kimliğinde ortalama AUC "
     "değeri +6, 0 ve −6 dB'de 0,988, 0,946 ve 0,840 bulunmuş; sıfırdan eğitilen log-mel autoencoder 0,923, 0,856 ve "
     "0,756 vermiştir. Üstünlük makineye bağlıdır ve düşük yanlış alarm bölgesini ölçen pAUC'de fark 0,02'nin altına "
     "iner. Yalnızca ses seviyesine bakan etiketsiz bir skor yaklaşık 0,79 AUC vermiş, ses seviyesi etkisi "
     "gömmelerden çıkarıldığında başarı düşmemiştir. Sıralı blok bölünmede autoencoder sonuçları 0,34'e varan farkla "
     "değişirken AST için bu fark en çok 0,08'dir. Gürültülü gömmeyi aynı klibin temiz gömmesine eşleyen küçük bir "
     "sinir ağı −6 dB'de AUC'yi yaklaşık 0,04 artırmıştır. Sonuçlar, önceden eğitilmiş ses temsillerinin hiç arıza "
     "örneği görmeden gürültülü ortamda güçlü bir başlangıç noktası sunduğunu, ancak üstünlüğün makineye ve ölçüte "
     "bağlı olduğunu göstermektedir.")
rich([("Anahtar Kelimeler: ", "b"), ("Anomali tespiti, makine sesi, MIMII, Audio Spectrogram Transformer, gözetimsiz "
      "öğrenme, gürültü dayanıklılığı", "")], after=12)

h("Abstract")
para("Since fault recordings are scarce in industrial machines, anomaly detectors must be built from healthy "
     "operating sounds only. This study examines frozen layer-wise representations of an Audio Spectrogram "
     "Transformer (AST) pre-trained on AudioSet for unsupervised anomaly detection on the pump recordings of the MIMII "
     "dataset at +6, 0 and −6 dB signal-to-noise ratio. Anomaly scores are computed with Mahalanobis and "
     "nearest-neighbour distances fitted on normal recordings only. Averaged over four pump IDs, AST yields an AUC of "
     "0.988, 0.946 and 0.840 at +6, 0 and −6 dB, whereas a log-mel autoencoder trained from scratch yields 0.923, "
     "0.856 and 0.756. The advantage is machine-dependent and the difference in pAUC, which measures the low false "
     "alarm region, falls below 0.02. A label-free loudness-only score reaches about 0.79 AUC, and removing loudness "
     "from the embeddings does not reduce performance. Under an ordered block split the autoencoder results change by "
     "up to 0.34 AUC, whereas AST changes by at most 0.08. A small neural network mapping noisy embeddings to the "
     "clean embeddings of the same clip improves AUC at −6 dB by about 0.04. The results show that pre-trained audio "
     "representations provide a strong starting point in noisy environments without seeing any fault examples, but "
     "their advantage depends on the machine and the metric.")
rich([("Keywords: ", "b"), ("Anomaly detection, machine sound, MIMII, Audio Spectrogram Transformer, unsupervised "
      "learning, noise robustness", "")], after=12)

h("Extended Abstract")
for t, body in (
    ("Purpose: ", "Acoustic monitoring is a low-cost route to predictive maintenance, but in real plants fault "
     "recordings are rare and background noise masks subtle machine-specific cues. This study asks how well frozen "
     "representations of a large pre-trained audio model separate faulty from healthy pump sounds when only normal "
     "data are available and the noise level varies."),
    ("Method: ", "The pump subset of MIMII (four machine IDs, 4,205 ten-second clips per SNR, +6/0/−6 dB) is used. "
     "Clip-level embeddings are extracted from all 13 layers of the AudioSet-fine-tuned AST without any training. "
     "Mahalanobis (Ledoit–Wolf covariance) and cosine k-NN scorers are fitted on normal training clips only. A "
     "DCASE-style log-mel dense autoencoder serves as baseline. The main protocol is a random split repeated with "
     "five seeds; an ordered block split is also reported. Layer and scorer choices were fixed before looking at "
     "test results. Two loudness controls (a loudness-only score and loudness-residualised embeddings) test whether "
     "performance stems from level differences. Extensions include embedding-space noise adaptation, layer fusion "
     "and a trained head."),
    ("Findings: ", "AST with layer averaging and Mahalanobis yields 0.988/0.946/0.840 AUC versus 0.923/0.856/0.756 "
     "for the autoencoder. The gain is large for id_02, negligible for id_06 and reversed for id_04; in pAUC the "
     "difference is below 0.02. Loudness alone gives about 0.79 AUC and residualising loudness does not lower AST "
     "performance. Intermediate layers (4–5) perform best (post hoc). AST is far less sensitive to the evaluation "
     "protocol (±0.08 vs. −0.34…+0.28). An MLP mapping noisy to clean embeddings, trained on normal clips only, "
     "improves −6 dB AUC by 0.036 (Mahalanobis) and 0.054 (1-NN); fusion and a trained head give gains within seed "
     "variability."),
    ("Conclusion: ", "Frozen pre-trained audio representations are a strong, protocol-robust starting point for "
     "unsupervised pump anomaly detection under noise, but conclusions should be stated per machine and per metric. "
     "Future work covers other machine types and pre-trained models, adaptation without paired clean data and "
     "validation-based layer selection."),
):
    rich([(t, "b"), (body, "")])

# ======================= 1. GİRİŞ =======================
h("1. Giriş")
para(P[16]); para(P[17])
para(P[19])
for i in range(20, 24):
    bullet(P[i])
para("Makalenin geri kalanı şu şekilde düzenlenmiştir: Bölüm 2 ilgili çalışmaları, Bölüm 3 veri setini, kullanılan "
     "modelleri ve değerlendirme protokollerini, Bölüm 4 bulguları, Bölüm 5 tartışmayı, Bölüm 6 ise sonuçları ve "
     "gelecek çalışmaları sunmaktadır.")
h("1.1. Problem tanımı ve araştırma soruları", 2)
para(P[26]); para(P[27])
for i in range(28, 33):
    bullet(P[i])

# ======================= 2. LİTERATÜR =======================
h("2. İlgili Çalışmalar")
for k, (hi, bi) in enumerate(((34, 35), (36, 37), (38, 39), (40, 41)), 1):
    h(f"2.{k}. " + P[hi].split(" ", 1)[1], 2); para(P[bi])

# ======================= 3. MATERYAL VE YÖNTEM =======================
h("3. Materyal ve Yöntem")
h("3.1. Veri seti", 2); para(P[55]); table(0, P[56], 3.5)
h("3.2. Önceden eğitilmiş model: AST", 2); para(P[44])
h("3.3. Anomali skorlayıcıları", 2); para(P[46]); bullet(P[47]); bullet(P[48])
h("3.4. Karşılaştırma tabanı", 2); para(P[50])
h("3.5. Uygulama akışı ve yazılım ortamı", 2); para(P[59])
figure("fig1.png", 6.0, "Şekil 1. Önerilen yöntemin (AST gömmesi + skorlayıcı) ve karşılaştırma tabanının "
       "(log-mel autoencoder) genel akışı. İki hat da yalnızca normal kliplerle kurulur.")
para(fx(P[52]))
h("3.6. Değerlendirme protokolleri ve ölçütler", 2)
for i in (63, 64, 65):
    bullet(P[i])
para(P[66])
h("3.7. Ses seviyesi kontrolü", 2); para(P[68])
h("3.8. Genişletme deneyleri", 2); para(P[70])
for i in (71, 72, 73):
    bullet(P[i])

# ======================= 4. BULGULAR =======================
h("4. Bulgular")
h("4.1. AST gömmeleriyle anomali tespiti", 2); para(fx(P[76])); table(1, P[77], 8.0)
h("4.2. Kimlik bazında sonuçlar ve ses seviyesi kontrolü", 2); para(P[80]); table(2, P[81], 2.5)
para(P[83]); table(3, P[84], 7.0)
h("4.3. Katman analizi", 2); para(P[87])
figure("fig2.png", 3.6, P[89]); para(P[90])
h("4.4. Eğitim–test gürültü uyumsuzluğu", 2); para(P[92])
figure("fig3.png", 6.0, P[94])
h("4.5. Log-mel autoencoder ile karşılaştırma ve protokol duyarlılığı", 2); para(P[96]); table(4, P[97], 2.5)
para(P[99]); table(5, P[100], 2.5)
figure("fig4.png", 5.0, P[103]); para(P[104]); table(6, P[105], 7.0)
h("4.6. Genişletme deneyleri", 2); para(fx(P[108])); para(P[109]); table(7, P[110], 8.0)
para(P[112]); table(8, P[113], 8.0)

# ======================= 5. TARTIŞMA =======================
h("5. Tartışma")
para("Araştırma sorularına verilen yanıtlar aşağıda özetlenmiştir:")
for i in range(116, 121):
    bullet(P[i])
para("Bulgular literatürle birlikte değerlendirildiğinde, önceden eğitilmiş genel ses temsillerinin makine sesi "
     "anomali tespitinde ince ayar yapılmadan da güçlü bir başlangıç noktası sunduğunu gösteren çalışmalarla "
     "(Saengthong ve Shinozaki, 2024; Müller vd., 2021) uyumludur. Bu çalışmanın katkısı, aynı sonucu sese özel bir "
     "dönüştürücünün katman temsilleriyle, üç gürültü düzeyinde ve ses seviyesi kontrolüyle birlikte göstermesidir. "
     "Öte yandan sonuçlar, ortalama AUC'ye dayalı tek bir karşılaştırmanın yanıltıcı olabileceğini göstermektedir: "
     "id_04'te sıfırdan eğitilen autoencoder daha iyidir ve düşük yanlış alarm bölgesinde (pAUC) iki yöntem arasındaki "
     "fark tohum değişkenliği düzeyine iner. Sahada kabul edilebilir yanlış alarm oranlarının düşük olduğu "
     "düşünüldüğünde, yöntem seçiminde makineye özgü doğrulama yapılması önerilir.")
para("Değerlendirme protokolüne duyarlılık bulgusu da yöntemsel açıdan önemlidir. Autoencoder sonuçlarının rastgele "
     "ve sıralı blok bölünme arasında yön değiştirecek ölçüde farklılaşması, MIMII üzerinde tek bir bölünmeyle "
     "raporlanan sonuçların dikkatle yorumlanması gerektiğini göstermektedir. Dondurulmuş AST temsillerinin bu "
     "duyarlılığı çok daha düşük göstermesi, temsillerin kayıt sırasındaki olası zamansal yapıdan daha az "
     "etkilendiğine işaret etmektedir; ancak bu olası neden bu çalışmada doğrudan sınanmamıştır.")
para("Gürültü uyarlaması, gürültünün gömme uzayında kısmen geri alınabildiğini göstermiştir. Ancak yöntem eğitimde aynı "
     "klibin temiz sürümünü gerektirdiğinden gerçek bir tesiste doğrudan uygulanabilir değildir; bu nedenle sonuç bir "
     "kavram kanıtı olarak değerlendirilmelidir.")

# ======================= 6. SONUÇ =======================
h("6. Sonuç ve Öneriler")
para(P[122]); para(P[123]); para(P[124]); para(P[125])

# ======================= BEYANLAR =======================
h("Beyanlar")
for t, body in (
    ("Etik kurul izni: ", "Bu çalışmada kamuya açık MIMII veri seti kullanılmıştır. Çalışma insan veya hayvan "
     "katılımcı içermediğinden etik kurul izni gerektirmemektedir."),
    ("Araştırma ve yayın etiği: ", "Bu çalışmanın hazırlanma sürecinde bilimsel ve etik ilkelere uyulduğu ve "
     "yararlanılan tüm çalışmaların kaynakçada belirtildiği beyan olunur."),
    ("Çıkar çatışması: ", "Yazar, bu çalışmayla ilgili herhangi bir çıkar çatışması bulunmadığını beyan eder."),
    ("Yazar katkıları: ", "Çalışmanın tasarımı, deneylerin yürütülmesi, analiz ve yazım yazar tarafından "
     "gerçekleştirilmiştir."),
    ("Finansman: ", "Bu çalışma herhangi bir kurum tarafından desteklenmemiştir."),
    ("Veri ve kod erişilebilirliği: ", "MIMII veri seti Zenodo üzerinden açık erişimlidir "
     "(https://doi.org/10.5281/zenodo.3384388). Deney kodları makul talep üzerine yazardan temin edilebilir."),
    ("Bilgi notu: ", "Bu çalışma, İstanbul Ticaret Üniversitesi Yapay Zekâ ve Uygulamaları dersi kapsamında Prof. Dr. "
     "Agah Tuğrul Korucu'nun yürüttüğü dönem projesinden türetilmiştir."),
    ("Yapay zekâ kullanım beyanı: ", P[127].replace("şahsım tarafından", "yazar tarafından")
     .replace("şahsıma aittir", "yazara aittir").replace("rapor ve sunum başlıklarının", "makale başlıklarının")),
):
    rich([(t, "b"), (body, "")])

# ======================= KAYNAKLAR =======================
h("Kaynaklar")
for i in range(129, 144):
    p = para(P[i], align=AL.LEFT, size=10)
    p.paragraph_format.left_indent = Cm(1.27); p.paragraph_format.first_line_indent = Cm(-1.27)

doc.save(OUT)
print("ok", OUT)
