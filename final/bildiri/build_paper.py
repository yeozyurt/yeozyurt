# IEEE konferans (SIU) formatında bildiri üretir.
import sys
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Mm, Inches

IMG = sys.argv[1]
OUT = sys.argv[2]
FONT = "Times New Roman"

doc = Document()
st = doc.styles["Normal"]
st.font.name = FONT; st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_before = Pt(0); st.paragraph_format.space_after = Pt(0)
st.paragraph_format.line_spacing = 1.0

s0 = doc.sections[0]
s0.page_width, s0.page_height = Mm(210), Mm(297)
s0.top_margin, s0.bottom_margin = Mm(19), Mm(43)
s0.left_margin = s0.right_margin = Mm(14.32)


def run(p, text, b=False, i=False, size=None, sc=False, sup=False):
    r = p.add_run(text); r.bold = b; r.italic = i; r.font.name = FONT
    if size: r.font.size = Pt(size)
    if sc: r.font.small_caps = True
    if sup: r.font.superscript = True
    return r


def para(text="", align=AL.JUSTIFY, size=10, b=False, i=False, before=0, after=0, indent=True):
    p = doc.add_paragraph(); p.alignment = align
    pf = p.paragraph_format; pf.space_before = Pt(before); pf.space_after = Pt(after)
    if indent: pf.first_line_indent = Mm(3.6)
    if text: run(p, text, b=b, i=i, size=size)
    return p


def rich(parts, size=10, indent=True, align=AL.JUSTIFY, after=0):
    """parts: [(metin, 'b'/'i'/'bi'/'')]"""
    p = para(indent=indent, align=align, after=after)
    for t, f in parts:
        run(p, t, b="b" in f, i="i" in f, size=size)
    return p


def h1(num, text):
    p = para(align=AL.CENTER, before=8, after=4, indent=False)
    run(p, f"{num}. ", size=10); run(p, text, size=10, sc=True)
    p.paragraph_format.keep_with_next = True


def h2(letter, text):
    p = para(align=AL.LEFT, before=4, after=2, indent=False)
    run(p, f"{letter}. {text}", i=True, size=10)
    p.paragraph_format.keep_with_next = True


def bullet(text):
    p = para(indent=False)
    p.paragraph_format.left_indent = Mm(3.6); p.paragraph_format.first_line_indent = Mm(-3.6)
    run(p, "•\u00a0" + text)


def table(caption_no, caption, rows, widths, bold_first_col=False, bold_rows=()):
    c = para(align=AL.CENTER, before=6, after=0, indent=False)
    run(c, f"TABLO {caption_no}", size=8, sc=True)
    c.paragraph_format.keep_with_next = True
    c2 = para(align=AL.CENTER, after=3, indent=False); run(c2, caption, size=8, sc=True)
    c2.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"; t.autofit = False
    tblPr = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(sum(widths) / 25.4 * 1440))); tw.set(qn("w:type"), "dxa")
    for old in tblPr.findall(qn("w:tblW")): tblPr.remove(old)
    tblPr.append(tw)
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w / 25.4 * 1440)))
    for ri, r in enumerate(rows):
        for ci, v in enumerate(r):
            cell = t.cell(ri, ci); cell.width = Mm(widths[ci])
            p = cell.paragraphs[0]; p.paragraph_format.first_line_indent = Mm(0)
            p.alignment = AL.LEFT if ci == 0 else AL.CENTER
            run(p, v, size=8, b=(ri == 0 or ri in bold_rows))
    sp = para(after=4, indent=False); sp.paragraph_format.line_spacing = Pt(4)
    return t


def figure(path, width_in, no, caption):
    p = para(align=AL.CENTER, before=6, indent=False)
    p.add_run().add_picture(path, width=Inches(width_in)); p.paragraph_format.keep_with_next = True
    c = para(align=AL.JUSTIFY, after=6, indent=False)
    run(c, f"Şekil {no}. ", size=8); run(c, caption, size=8)


# ---------------- Başlık bloğu (tek sütun) ----------------
p = para(align=AL.CENTER, after=4, indent=False)
run(p, "Gürültülü Fabrika Ortamında Pompa Seslerinden Önceden Eğitilmiş Ses Temsilleriyle Gözetimsiz Anomali Tespiti", size=22)
p = para(align=AL.CENTER, after=10, indent=False)
run(p, "Unsupervised Anomaly Detection of Pump Sounds in Noisy Factory Environments Using Pre-trained Audio Representations", size=14)
p = para(align=AL.CENTER, indent=False); run(p, "Rümeysa Betül Özyurt", size=11)
p = para(align=AL.CENTER, indent=False); run(p, "Bilgisayar Mühendisliği Tezli Yüksek Lisans Programı, Lisansüstü Eğitim Enstitüsü", i=True, size=10)
p = para(align=AL.CENTER, indent=False); run(p, "İstanbul Ticaret Üniversitesi, İstanbul, Türkiye", i=True, size=10)
p = para(align=AL.CENTER, after=12, indent=False); run(p, "Öğrenci No: 26TBİL007", size=10)

sec = doc.add_section(WD_SECTION.CONTINUOUS)
cols = sec._sectPr.find(qn("w:cols"))
if cols is None:
    cols = OxmlElement("w:cols"); sec._sectPr.append(cols)
cols.set(qn("w:num"), "2"); cols.set(qn("w:space"), str(int(4.22 / 25.4 * 1440)))

# ---------------- Özetçe / Abstract ----------------
rich([("Özetçe—", "bi"), (
    "Endüstriyel makinelerde arıza kayıtları seyrek olduğundan anomali dedektörlerinin yalnızca normal "
    "çalışma sesleriyle kurulması gerekir. Bu çalışmada MIMII veri setinin pompa kayıtları üzerinde, AudioSet ile "
    "önceden eğitilmiş Audio Spectrogram Transformer (AST) modelinin dondurulmuş katman temsilleri +6, 0 ve −6 dB "
    "sinyal-gürültü oranında (SNR) gözetimsiz anomali tespiti için incelenmiştir. Anomali skoru yalnızca normal "
    "kayıtlardan kurulan Mahalanobis ve en yakın komşu uzaklığıyla hesaplanmıştır. Dört pompa kimliğinde ortalama AUC "
    "+6, 0 ve −6 dB'de 0,988, 0,946 ve 0,840 bulunmuş; sıfırdan eğitilen log-mel autoencoder 0,923, 0,856 ve 0,756 "
    "vermiştir. Üstünlük makineye bağlıdır ve düşük yanlış alarm bölgesini ölçen pAUC'de fark 0,02'nin altına iner. "
    "Ses seviyesi etkisi gömmelerden çıkarıldığında başarı düşmemiştir. Sıralı blok bölünmede autoencoder sonuçları "
    "0,34'e varan farkla değişirken AST için fark en çok 0,08'dir. Gürültülü gömmeyi aynı klibin temiz gömmesine "
    "eşleyen küçük bir sinir ağı −6 dB'de AUC'yi yaklaşık 0,04 artırmıştır.", "b")], size=9, indent=False, after=4)
rich([("Anahtar Kelimeler—", "bi"), ("anomali tespiti, makine sesi, MIMII, Audio Spectrogram Transformer, "
      "gözetimsiz öğrenme, gürültü dayanıklılığı.", "b")], size=9, indent=False, after=6)
rich([("Abstract—", "bi"), (
    "Since fault recordings are scarce in industrial machines, anomaly detectors must be built from normal "
    "operating sounds only. This study examines frozen layer-wise representations of an Audio Spectrogram Transformer "
    "(AST) pre-trained on AudioSet for unsupervised anomaly detection on the pump recordings of the MIMII dataset at "
    "+6, 0 and −6 dB signal-to-noise ratio. Anomaly scores are computed with Mahalanobis and nearest-neighbour "
    "distances fitted on normal clips only. Averaged over four pump IDs, AST yields an AUC of 0.988, 0.946 and 0.840, "
    "while a log-mel autoencoder trained from scratch yields 0.923, 0.856 and 0.756. The advantage is machine-dependent "
    "and shrinks below 0.02 in pAUC. Removing loudness from the embeddings does not reduce performance. Under an "
    "ordered block split the autoencoder changes by up to 0.34 AUC, whereas AST changes by at most 0.08. A small "
    "network mapping noisy embeddings to clean ones improves AUC at −6 dB by about 0.04.", "b")], size=9, indent=False, after=4)
rich([("Keywords—", "bi"), ("anomaly detection, machine sound, MIMII, Audio Spectrogram Transformer, unsupervised "
      "learning, noise robustness.", "b")], size=9, indent=False, after=2)

# ---------------- I. GİRİŞ ----------------
h1("I", "Giriş")
para("Pompa, fan ve vana gibi makineler arızalanmaya başladığında çıkardıkları ses değişir. Bu değişimi mikrofonlarla "
     "otomatik olarak yakalamak, kestirimci bakımın ucuz ve kurulumu kolay bir yoludur. Gerçek tesislerde iki zorluk "
     "vardır: arıza kayıtları seyrektir ve her arıza türü önceden kaydedilemez; ayrıca kayıtlar fabrika gürültüsü "
     "altında alınır ve düşük SNR'da makineye özgü ince farklar kaybolabilir. Bu nedenle problem, yalnızca normal "
     "seslerle kurulan ve her kayıt için bir anomali skoru üreten gözetimsiz bir dedektör olarak ele alınır [1], [2].")
para("Bu çalışmada AudioSet [4] ile önceden eğitilmiş AST modelinin [3] dondurulmuş temsillerinin, MIMII pompa "
     "kayıtlarında [1] üç gürültü düzeyinde anomali tespiti için ne kadar elverişli olduğu incelenmiştir. "
     "Çalışmanın katkıları şunlardır:")
bullet("AST'nin 13 katmanından çıkarılan gömmelerle üç SNR'da ve dört pompa kimliğinde etiketsiz performansın "
       "sistematik olarak raporlanması,")
bullet("başarının ses şiddetinden gelip gelmediğinin ses seviyesi kontrolleriyle sınanması,")
bullet("değerlendirme protokolünün (rastgele ve sıralı blok bölünme) sonuca etkisinin AST ve autoencoder için gösterilmesi,")
bullet("gürültülü gömmeyi temiz gömmeye eşleyen, yalnızca normal kayıtlarla eğitilen bir uyarlama modelinin sınanması.")

# ---------------- II. İLGİLİ ÇALIŞMALAR ----------------
h1("II", "İlgili Çalışmalar")
para("MIMII; vana, pompa, fan ve kızak ray makinelerinin normal ve anormal seslerini, gerçek fabrika gürültüsü "
     "karıştırılmış olarak +6, 0 ve −6 dB SNR'da içerir [1]. DCASE 2020 Görev 2, makine durumu izleme için gözetimsiz "
     "anormal ses tespitini tanımlamış ve temel yöntem olarak log-mel autoencoder önermiştir [2]. Makine kimliğinden "
     "türetilen kendi kendine denetimli sınıflandırma bu temel yönteme göre ortalama AUC'yi %12,8'in üzerinde "
     "artırmıştır [5]. Çağlar [6], MIMII'de 110 istatistiksel öznitelik ve açıklanabilir yapay zekâ yöntemleriyle "
     "pompalarda yüksek AUC bildirmiş, ancak öznitelik seçimi etiketli modellere dayanmıştır.")
para("Önceden eğitilmiş temsiller de bu alanda denenmiştir: büyük bir çıkarıcının genel temsilleri ince ayarsız olarak "
     "en yakın komşu skoruyla [7], önceden eğitilmiş ses modelleri LoRA ile ince ayarlanarak [8], ImageNet evrişimli "
     "ağlarının öznitelikleri ise yalnızca −6 dB'de [9] kullanılmıştır. Zhang ve Lai [10], MIMII pompalarında hafif "
     "bir AST türevini gözetimli sınıflandırıcı olarak eğitmiştir. İncelenen yayınlarda sese özel ön eğitimli bir "
     "dönüştürücünün dondurulmuş katman temsillerini gözetimsiz skorlamayla, üç SNR'da, katman analizi ve ses seviyesi "
     "kontrolüyle birlikte değerlendiren bir çalışmaya rastlanmamıştır.")

# ---------------- III. YÖNTEM ----------------
h1("III", "Yöntem")
h2("A", "Veri")
para("MIMII 1.0 sürümünün pompa kayıtları (Zenodo 3384388) kullanılmıştır. Dört pompa kimliği (id_00, 02, 04, 06) "
     "için 10 saniyelik, 16 kHz kayıtlar vardır ve aynı kayıtların +6, 0 ve −6 dB sürümleri bulunur. Her SNR'da 4.205 "
     "klip (3.749 normal, 456 anormal) kullanılmış, sekiz kanallı diziden yalnızca birinci mikrofon kanalı alınmıştır.")
h2("B", "Temsil çıkarımı")
para("AudioSet üzerinde ince ayarlı AST kontrol noktası (MIT/ast-finetuned-audioset-10-10-0.4593) dondurulmuş "
     "olarak kullanılmıştır. Model 1024 kare × 128 mel bandı log-mel girdiyi on iki dönüştürücü bloğundan geçirir. Her "
     "klip için gömme çıkışı ve on iki blok olmak üzere 13 katmanın 768 boyutlu temsili, yama belirteçlerinin ortalaması "
     "alınarak kaydedilmiştir. Önceden belirlenen iki seçenek raporlanmıştır: son blok ve 1–12. blokların ortalaması "
     "(katman ort.).")
h2("C", "Anomali skorlayıcıları")
para("Skorlayıcılar yalnızca normal eğitim gömmeleriyle kurulur. En yakın komşu skoru, kosinüs uzaklığında en yakın "
     "k (1 ve 5) normal örneğe ortalama uzaklıktır [11]. Mahalanobis skoru s(x) = (x − μ)ᵀ Σ̂⁻¹ (x − μ) biçimindedir; "
     "kayıt sayısı (600–900) boyuta (768) yakın olduğundan Σ̂ Ledoit–Wolf büzülmesiyle kestirilmiştir [12], [13].")
h2("D", "Karşılaştırma tabanı")
para("Sıfırdan eğitilen yöntem olarak DCASE temel yöntemine benzer [2] bir log-mel Dense autoencoder kurulmuştur: "
     "128 mel bandı, 5 kare birleştirilerek 640 boyutlu girdi, 640–4×128–8–4×128–640 mimari, MSE kaybı, Adam, 30 "
     "epoch. Skor, klipteki ortalama yeniden üretme hatasıdır.")
h2("E", "Değerlendirme")
para("Ana protokol rastgele bölünmedir: her kimlikte test kümesi tüm anormaller ile eşit sayıda rastgele normalden "
     "oluşur, kalan normaller eğitimdir; bölünme beş tohumla tekrarlanır ve üç SNR'da aynı klipler seçilir. Ayrıca "
     "dosya sırasına göre son %20'nin test olduğu sıralı blok bölünme raporlanmıştır. Ölçütler AUC ve yanlış alarm "
     "oranı ≤ 0,1 için standartlaştırılmış pAUC'dir [14]. Katman ve skorlayıcı seçimi test sonucuna bakılarak "
     "yapılmamıştır. Başarının ses şiddetinden gelip gelmediğini sınamak için (i) yalnızca klip log-RMS değerine "
     "bakan etiketsiz bir skor ve (ii) log-RMS'in birinci ve ikinci derece etkisi ridge regresyonuyla çıkarılmış "
     "gömmeler kullanılmıştır.")
h2("F", "Gömme uzayında gürültü uyarlaması")
para("Gürültülü SNR'ın (0 ve −6 dB) gömmesini aynı klibin +6 dB gömmesine eşleyen bir model, yalnızca normal eğitim "
     "kliplerinde öğrenilmiştir: ridge regresyonu ve tek gizli katmanlı sinir ağı (MLP, 768–512–768). Test klipleri "
     "eşlemeden geçirilir, skorlayıcı +6 dB normal gömmeleriyle kurulur. Yöntem eğitimde aynı klibin temiz sürümünün "
     "bulunduğunu varsayar. Ek olarak katman grupları birleştirme ve gömmeler üzerinde küçük bir autoencoder kafası "
     "denenmiştir. Bu deneyler 3 tohumla çalıştırılmıştır. Uygulama Python, PyTorch, Hugging Face Transformers ve "
     "scikit-learn [15] ile Google Colab (T4 GPU) üzerinde yapılmıştır.")

# ---------------- IV. BULGULAR ----------------
h1("IV", "Bulgular")
h2("A", "Genel sonuçlar")
para("Tablo I, dört kimliğin ortalama AUC değerlerini vermektedir. Tüm AST yapılandırmalarında AUC +6 dB'de yaklaşık "
     "0,98'dir ve gürültüyle yumuşak biçimde düşer. En iyi önceden belirlenmiş yapılandırma katman ortalaması ile "
     "Mahalanobis'tir. Autoencoder'a göre fark 0,065 / 0,090 / 0,084 AUC'dir. Ancak düşük yanlış alarm bölgesinde "
     "(pAUC) fark 0,021 / −0,002 / 0,014'e iner; AST'nin AUC üstünlüğünün önemli bir kısmı yüksek yanlış alarm "
     "bölgesinden gelmektedir.")
table("I", "Dört kimliğin ortalama AUC değeri (rastgele bölünme)", [
    ["Yöntem", "+6 dB", "0 dB", "−6 dB"],
    ["AST katman ort. + Mahalanobis", "0,988", "0,946", "0,840"],
    ["AST son katman + Mahalanobis", "0,984", "0,935", "0,827"],
    ["AST katman ort. + 1-NN", "0,985", "0,937", "0,823"],
    ["AST son katman + 1-NN", "0,984", "0,932", "0,812"],
    ["Yalnızca ses seviyesi (kontrol)", "0,793", "0,790", "0,783"],
    ["AST, seviyesi çıkarılmış gömme", "0,990", "0,954", "0,854"],
    ["Log-mel autoencoder (3 tohum)", "0,923", "0,856", "0,756"],
], [44, 12, 12, 12], bold_rows=(1,))
h2("B", "Kimlik bazında sonuçlar ve ses seviyesi")
para("Tablo II, üstünlüğün makineye bağlı olduğunu göstermektedir. id_02'de autoencoder tüm SNR'larda zayıftır ve "
     "fark 0,25–0,28 AUC'dir; id_06'da iki yöntem hemen hemen aynıdır; id_04'te ise autoencoder daha iyidir ve AST'nin "
     "−6 dB'deki kaybı 0,117'ye ulaşır. Yalnızca ses seviyesine bakan skor ortalamada yaklaşık 0,79 AUC verir; id_00'da "
     "bu skor 0,95–0,96'ya çıkar, yani bu kimlikte arıza büyük ölçüde daha yüksek ses olarak görünür. Seviye etkisi "
     "gömmelerden çıkarıldığında AST'nin AUC'si düşmemiş, hafifçe artmıştır (Tablo I); başarı ses şiddetiyle "
     "açıklanamamaktadır. Kontrol yalnızca RMS düzeyini kapsar.")
table("II", "Kimlik bazında AUC: AST (katman ort. + Mahalanobis) ve autoencoder (AE)", [
    ["Kimlik", "AST +6", "AE +6", "AST 0", "AE 0", "AST −6", "AE −6"],
    ["id_00", "0,981", "0,977", "0,938", "0,788", "0,895", "0,730"],
    ["id_02", "0,988", "0,717", "0,954", "0,703", "0,865", "0,585"],
    ["id_04", "0,990", "1,000", "0,952", "0,998", "0,859", "0,976"],
    ["id_06", "0,994", "0,996", "0,940", "0,935", "0,741", "0,734"],
    ["Ortalama", "0,988", "0,923", "0,946", "0,856", "0,840", "0,756"],
], [17, 10.5, 10.5, 10.5, 10.5, 10.5, 10.5], bold_rows=(5,))
h2("C", "Katman analizi ve gürültü uyumsuzluğu")
para("Şekil 1'e göre gömme çıkışı ve ilk bloklar zayıftır (−6 dB'de 0,67 ve 0,77). AUC ara bloklarda en yüksektir "
     "(4. blok: 0,997 / 0,964 / 0,847) ve son bloklara doğru düşer (12. blok: 0,984 / 0,935 / 0,827). Bu, test "
     "sonuçları üzerinde yapılmış bir gözlemdir. Çapraz SNR değerlendirmesinde +6 dB ile kurulan model −6 dB'de 0,785, "
     "−6 dB ile kurulan model +6 dB'de 0,911 vermiştir; 0 dB ile eğitim her üç koşulda eşleşen koşula yakın kalmıştır "
     "(0,982 / 0,946 / 0,839).")
figure(f"{IMG}/fig2.png", 2.3, 1, "AST katmanlarına göre ortalama AUC (Mahalanobis, rastgele bölünme, dört kimlik ve beş "
       "tohum ortalaması). 0 = gömme çıkışı, 1–12 = dönüştürücü blokları.")
h2("D", "Protokol duyarlılığı")
para("Sıralı blok bölünmede autoencoder'ın kimlik ve SNR bazındaki AUC değeri rastgele bölünmeye göre −0,34 ile +0,28 "
     "arasında değişmekte ve farkın yönü kimliğe göre tersine dönmektedir (id_00'da 0,80 / 0,45 / 0,42; id_02'de 0,72 "
     "yerine 0,99). AST için aynı fark en fazla ±0,08'dir (Şekil 2). Blok testinde yalnızca 20–29 anormal klip "
     "bulunduğundan ana sonuçlar için rastgele bölünme kullanılmıştır.")
figure(f"{IMG}/fig4.png", 3.3, 2, "Rastgele ve sıralı blok bölünmede ortalama AUC: AST (katman ort. + Mahalanobis) ve "
       "log-mel autoencoder. Çubuklar kimlikler arası standart sapmadır.")
h2("E", "Gürültü uyarlaması ve diğer genişletmeler")
para("Tablo III'e göre MLP eşlemesi Mahalanobis ile −6 dB'de AUC'yi 0,036, 1-NN ile 0,054 artırmış ve 12 (kimlik, "
     "tohum) çiftinin 11'inde uyarlamasız referansın üstüne çıkmıştır. Kazanç kimliğe bağlıdır (id_06'da +0,083, "
     "id_04'te ≈ 0). Doğrusal eşleme kazanç sağlamamıştır. Katman birleştirme ve gömme üzerinde eğitilen autoencoder "
     "kafası 0,01–0,02 AUC'lik, tohum değişkenliği sınırında kazançlar vermiştir.")
table("III", "Gömme uzayında gürültü uyarlaması (AUC, katman ort., 3 tohum)", [
    ["Yöntem", "0 dB", "−6 dB"],
    ["Ham + Mahalanobis (referans)", "0,950", "0,832"],
    ["Uyarlamasız + Mahalanobis", "0,948", "0,777"],
    ["Ridge eşleme + Mahalanobis", "0,952", "0,836"],
    ["MLP eşleme + Mahalanobis", "0,967", "0,868"],
    ["Ham + 1-NN (referans)", "0,940", "0,818"],
    ["Uyarlamasız + 1-NN", "0,924", "0,752"],
    ["MLP eşleme + 1-NN", "0,953", "0,872"],
], [46, 14, 14], bold_rows=(4, 7))

# ---------------- V. SONUÇ ----------------
h1("V", "Sonuç")
para("AudioSet ile önceden eğitilmiş AST'nin dondurulmuş temsilleri, hiç arıza örneği görmeden ve hiç eğitim "
     "yapılmadan MIMII pompa kayıtlarında +6, 0 ve −6 dB'de 0,988, 0,946 ve 0,840 ortalama AUC vermiştir. Sıfırdan "
     "eğitilen log-mel autoencoder ortalamada daha düşük kalmış, ancak üstünlük makineye bağlı çıkmış ve pAUC'de fark "
     "0,02'nin altına inmiştir. Bu nedenle sonuç, \"AST ortalama AUC'de ve gürültüye karşı daha iyi, ama makineye ve "
     "ölçüte bağlı\" biçiminde özetlenmelidir. Başarı ses şiddetiyle açıklanamamakta, AST değerlendirme protokolüne "
     "autoencoder'dan çok daha az duyarlı kalmaktadır. Gömme uzayında öğrenilen gürültü uyarlaması −6 dB'de anlamlı "
     "bir kazanç sağlamış, ancak eşleşmiş temiz kayıt gerektirdiğinden bir kavram kanıtı olarak kalmıştır.")
para("Sınırlılıklar: tek veri seti ve tek makine türü, tek önceden eğitilmiş model, yalnızca RMS düzeyini kapsayan "
     "ses seviyesi kontrolü ve test sonuçları üzerinde yapılan katman analizi. Gelecek çalışmalarda PANNs ve BEATs gibi "
     "farklı modeller ile fan, vana ve kızak ray makineleri, yapay gürültü karıştırılarak eşleşmiş veri gerektirmeyen "
     "uyarlama ve ayrı bir doğrulama kümesiyle katman seçimi incelenecektir.")

p = para(align=AL.CENTER, before=8, after=4, indent=False); run(p, "Bilgi Notu", size=10, sc=True)
para("Bu çalışma, İstanbul Ticaret Üniversitesi Yapay Zekâ ve Uygulamaları dersi kapsamında Prof. Dr. Agah Tuğrul "
     "Korucu'nun yürüttüğü ders için hazırlanmıştır. Literatür taraması, kodların tamamlanması, sonuçların "
     "yorumlanması ve şekillerin hazırlanmasında Anthropic'in Claude yapay zekâ asistanından yararlanılmıştır; "
     "deneyler yazar tarafından Google Colab ortamında çalıştırılmış, kaynaklar yayıncı sayfalarından doğrulanmıştır.",
     size=9)

# ---------------- KAYNAKLAR ----------------
p = para(align=AL.CENTER, before=8, after=4, indent=False); run(p, "Kaynaklar", size=10, sc=True)
REFS = [
    "H. Purohit, R. Tanabe, K. Ichige, T. Endo, Y. Nikaido, K. Suefusa ve Y. Kawaguchi, \"MIMII dataset: Sound dataset for malfunctioning industrial machine investigation and inspection,\" in Proc. DCASE2019 Workshop, 2019, pp. 209–213.",
    "Y. Koizumi vd., \"Description and discussion on DCASE2020 challenge task2: Unsupervised anomalous sound detection for machine condition monitoring,\" arXiv:2006.05822, 2020.",
    "Y. Gong, Y.-A. Chung ve J. Glass, \"AST: Audio spectrogram transformer,\" in Proc. Interspeech, 2021, pp. 571–575, doi: 10.21437/Interspeech.2021-698.",
    "J. F. Gemmeke vd., \"Audio Set: An ontology and human-labeled dataset for audio events,\" in Proc. IEEE ICASSP, 2017.",
    "R. Giri, S. V. Tenneti, F. Cheng, K. Helwani, U. Isik ve A. Krishnaswamy, \"Self-supervised classification for detecting anomalous sounds,\" in Proc. DCASE2020 Workshop, 2020, pp. 46–50.",
    "B. S. Çağlar, \"Açıklanabilir yapay zeka ve akustik sinyaller kullanılarak endüstriyel makinelerde anomali tespiti,\" Yüksek lisans tezi, Sakarya Üniversitesi, 2025. [Çevrimiçi]. Erişim: https://hdl.handle.net/20.500.12619/103080",
    "P. Saengthong ve T. Shinozaki, \"Deep generic representations for domain-generalized anomalous sound detection,\" arXiv:2409.05035, 2024.",
    "X. Zheng vd., \"Improving anomalous sound detection via low-rank adaptation fine-tuning of pre-trained audio models,\" arXiv:2409.07016, 2024.",
    "R. Müller, F. Ritz, S. Illium ve C. Linnhoff-Popien, \"Acoustic anomaly detection for machine sounds based on image transfer learning,\" in Proc. ICAART, vol. 2, 2021, pp. 49–56.",
    "H. Zhang ve Y.-H. Lai, \"A lightweight audio spectrogram transformer for robust pump anomaly detection,\" Machines, vol. 14, no. 1, Art. 114, 2026, doi: 10.3390/machines14010114.",
    "L. Bergman, N. Cohen ve Y. Hoshen, \"Deep nearest neighbor anomaly detection,\" arXiv:2002.10445, 2020.",
    "O. Ledoit ve M. Wolf, \"A well-conditioned estimator for large-dimensional covariance matrices,\" J. Multivariate Anal., vol. 88, no. 2, pp. 365–411, 2004.",
    "K. Lee, K. Lee, H. Lee ve J. Shin, \"A simple unified framework for detecting out-of-distribution samples and adversarial attacks,\" in Proc. NeurIPS, vol. 31, 2018.",
    "D. K. McClish, \"Analyzing a portion of the ROC curve,\" Med. Decis. Making, vol. 9, no. 3, pp. 190–195, 1989.",
    "F. Pedregosa vd., \"Scikit-learn: Machine learning in Python,\" J. Mach. Learn. Res., vol. 12, pp. 2825–2830, 2011.",
]
for k, r in enumerate(REFS, 1):
    p = para(indent=False, size=8, align=AL.LEFT)
    p.paragraph_format.left_indent = Mm(6); p.paragraph_format.first_line_indent = Mm(-6)
    run(p, f"[{k}]\t{r}", size=8)

doc.save(OUT)
print("ok", OUT)
