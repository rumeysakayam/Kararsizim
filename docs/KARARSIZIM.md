# Kararsızım

Codex için ürün tanımı, prototip kapsamı ve faz bazında uygulama promptları.

## 1. Ürün

Kararsızım, günlük kararlar için hızlıca fikir toplamayı sağlayan, herkese açık bir anket uygulamasıdır. Örneğin bir üye “Bu akşam ne yapsam?” diye sorabilir ve “Sinemaya gitsem” ile “Restorana gitsem” seçeneklerini ekleyebilir. Bağlantıyı alan kişi hesap açmadan oy verebilir.

| İşlem | Misafir | Oturum açmış üye |
| --- | --- | --- |
| Genel akışı ve tekil anketleri görme | Evet | Evet |
| Tek seçenek işaretleyerek oy verme | Evet | Evet |
| Sonuçları görme | Evet | Evet |
| Anket oluşturma | Kayıt ve giriş gerekli | Evet |
| Bir anketin bağlantısını paylaşma | Evet | Evet |

Bütün anketler aynı genel akışa girer. Arkadaşlık, takip, kişiselleştirilmiş akış, yorumlar, direkt mesaj, bildirim, medya yükleme ve herkese açık profil sayfaları prototip kapsamı dışındadır. Üretim öncesi değerlendirilecek işler arasında anket düzenleme ve kaldırma, süreli anketler, kötüye kullanım bildirimi, e-posta doğrulama, parola sıfırlama ve gelişmiş oy koruması yer alır.

### Prototip kararları

- Anketler oluşturulur oluşturulmaz yayınlanır ve açık kalır. Her anketin paylaşılabilir bir detay adresi vardır. Üyeler kendi anketlerine de oy verebilir.
- Oy başına tek seçenek işaretlenir. Kaydedilmiş oy değiştirilemez veya geri alınamaz. Sonuçlar oydan önce ve sonra görülebilir.
- Akış yeni anketleri önce gösterir. Tarih eşitse anket kimliği ile sıralama sabitlenir. Sayfa başına 12 anket yeterlidir.
- Kayıtta e-posta, kullanıcı adı, parola ve parola tekrarı alınır. Giriş e-posta ve parola ile yapılır. Anket kartında ve detayında yazarın yalnızca kullanıcı adı görünür.
- Türkçe arayüz kullanılır. Tarih ve saatler Türkiye saat diliminde gösterilir.

## 2. Sayfalar ve etkileşimler

| Yol | Sayfa veya işlem | Davranış |
| --- | --- | --- |
| `/` | Anket akışı | Soru, yazar kullanıcı adı, tarih, seçenekler ve toplam oy. Her kart anket detayına gider. |
| `/anket/<uuid>/` | Anket detayı | Soru, seçenekler, oy formu, her seçenek için oy sayısı ve yüzdesi, toplam oy ve paylaşılabilir adres. |
| `/anket/<uuid>/oy/` | Oy gönderimi | Yalnızca POST. Seçimi doğrular, sonucu kaydeder ve detay sayfasına yönlendirir. |
| `/anket/yeni/` | Yeni anket | Üye formu görür. Misafir girişe yönlenir ve güvenli dönüş adresiyle devam edebilir. |
| `/kayit/` | Kayıt | Başarıdan sonra oturum aç ve güvenli dönüş adresine ya da ana sayfaya yönlendir. |
| `/giris/` | Giriş | Başarıdan sonra güvenli dönüş adresine ya da ana sayfaya yönlendir. |
| `/cikis/` | Çıkış | CSRF korumalı POST ile oturumu sonlandır ve ana sayfaya yönlendir. |

- **Akış:** Üstte Kararsızım marka adı, “Anket oluştur” düğmesi ve oturuma uygun hesap bağlantıları. Akış boşsa ilk anketi oluşturma çağrısı göster. Kartlardan detay sayfasına geçiş kolay olsun.
- **Oylama:** Radyo düğmeleri ve “Oy ver” düğmesi kullan. Seçim yapılmadan gönderime anlaşılır hata göster. Oy verildikten sonra işaretlenen seçeneği metinle belirt ve formu “Oyun kaydedildi” durumu ile değiştir. İkinci gönderimde mevcut oyu koru ve bunu kullanıcıya bildir.
- **Sonuçlar:** Yüzdeyi seçenek oyu / toplam oy üzerinden tam sayıya yuvarla. Yuvarlama nedeniyle toplam %100’den sapabilir. Sıfır oyda her seçenek için %0 göster. Beraberlikte bütün seçeneklerin sayıları ve yüzdeleri normal görünür. Sonuç çubuklarının yanında metin değerleri bulunur.
- **Yeni anket:** İki boş seçenekle aç. “Seçenek ekle” ile beşe kadar çık, ikiden fazla alan varsa kaldırmaya izin ver. Başarılı gönderimden sonra oluşturulan ankete yönlendir. Hatalı gönderimde form girdileri ve alan bazındaki Türkçe hata mesajları korunsun. JavaScript kapalıyken beş alanı sun ve son üçünü isteğe bağlı tut.
- **Paylaşım:** Detay adresini kopyalayan küçük bir düğme ekle. Tarayıcı kopyalamayı desteklemediğinde adres seçilebilir olsun.
- **Hata durumları:** Geçersiz anket bağlantısı için Türkçe 404, geçersiz form için alan bazında mesaj, giriş hatası için genel mesaj göster. Beklenmedik hatalarda kullanıcıya iç sistem ayrıntısı sunma.

## 3. Kurallar ve veri modeli

### Kullanıcı ve anket doğrulaması

- Kullanıcı adı 3–24 karakter. Harf, rakam ve alt çizgi kabul et. E-posta ve kullanıcı adında baştaki ve sondaki boşlukları temizle, benzersizliği büyük/küçük harften bağımsız uygula. Kullanıcı adını girilen biçimiyle göster. E-posta normalizasyonunu kayıt ve girişte aynı uygula. Eşzamanlı kayıtlardaki çakışmaları veritabanı kısıtları ve Türkçe hata mesajlarıyla ele al.
- Parola için Django parola doğrulayıcılarını ve parola saklama mekanizmasını kullan. E-posta halka açık HTML’de, veri yanıtlarında veya herkese açık profil benzeri alanlarda yer almaz.
- Soru 5–180, seçenekler 1–80 karakter. Sayım kırpılmış metin üzerinden yapılır. Boş veya yalnızca boşluk içeren alanları seçenek sayma. 2–5 dolu seçenek gerekir. Aynı ankette büyük/küçük harf ve çevre boşlukları dışında eşleşen seçenekleri reddet. Anketi ve seçeneklerini tek işlemde kaydet. Alan sınırları ve seçenek adedi, tarayıcıdaki kontrollerden bağımsız olarak Django formunda doğrulanır.
- Oy ancak URL’deki ankete ait bir seçenek için kabul edilir. UID ve form verisi sunucuda doğrulanır. Veriyi değiştiren tüm işlemler POST ve CSRF korumalıdır.

### Modeller

| Model | Alanlar ve kurallar |
| --- | --- |
| `User` | Özel Django kullanıcısı. E-posta ile giriş, benzersiz e-posta ve kullanıcı adı, Django parola ve yetki alanları. `AUTH_USER_MODEL` ilk migration çalışmadan önce tanımlanır. |
| `Poll` | UUID, yazar FK, soru, oluşturulma zamanı. Akış için oluşturulma zamanı ve kimlik üzerinden sıralama ve uygun indeks. |
| `PollOption` | Anket FK, metin, sıra (1–5). Anket ve sıra ikilisi benzersiz. |
| `Vote` | Anket FK, seçenek FK, oy zamanı, nullable üye FK ve zorunlu tarayıcı kimliği özeti. Anket ve tarayıcı özeti ikilisi benzersiz. Üye FK bulunduğunda anket ve üye ikilisi de benzersiz. |

Oylama servisi seçeneği ilgili anket üzerinden seçer. Modelde hem anket hem seçenek FK’si bulunduğu için diğer yazma kanalları da aynı tutarlılık kuralını izler. Oy sayıları `Vote` kayıtlarından türetilir. Detayda tek toplu sayım kullan, akışta kart başına ayrı sorgu açma. İstemciden gelen toplam veya yüzde değerlerini kabul etme.

### Misafir oyunun kimliği

1. Sunucu, kullanıcı anket detayına geldiğinde tarayıcı için rastgele ve tahmin edilemez bir kimliği imzalı bir çerezde gönderir. Önerilen geçerlilik 180 gün. Çerez `HttpOnly`, `SameSite=Lax` ve HTTPS ortamında `Secure` olur. Çerez değerinin özeti oy kaydında saklanır.
2. Oy için geçerli imzalı çerez gerekir. Çerez yoksa kullanıcıyı detay sayfasına döndür ve yeniden denemeyi söyle. Tarayıcı çerezleri kalıcı olarak engelliyorsa oylama yapılamadığını açıkça göster. Hesap işlemleri bu çerezi silmez.
3. Oy hem tarayıcıya hem varsa üye hesabına bağlıdır. Aynı tarayıcıdaki misafir oyunu girişten sonra da mevcut oy olarak göster. Aynı hesap başka tarayıcıdan giriş yaptığında kendi üye oyunu görebilir. İki farklı kayıt bulunursa ekranda hesap oyuna öncelik ver, iki kaydı da koru.
4. Tekrar gönderim ve eşzamanlı isteklerde veritabanı benzersizlik kısıtları belirleyicidir. Oy ekleme atomik yapılır. Benzersizlik çakışmasından sonra işlem geri alınıp mevcut oy okunur. Diğer veritabanı hataları tekrar oy mesajı olarak gösterilmez.

Çerezin silinmesi, süresinin dolması veya farklı tarayıcı kullanılması misafir için yeni kimlik yaratır. Paylaşılan tarayıcıda ilk oy sonraki kullanıcıların aynı ankete oy vermesini engeller. Bu prototip kararı, hızlı ve hesapsız katılım için seçilmiştir. Kullanıcıya “Bir tarayıcıdan anket başına bir oy” kuralı kısa bir dille gösterilir.

## 4. Arayüz

- Mobil öncelikli, açık arka plan ve beyaz kartlar. Başlangıç paleti arka plan için `#FFF9F4`, metin için `#211A35`, ana düğme için `#6330C7` ve yumuşak vurgu alanları için `#FFE1D5`. Uygulamada kontrastı doğrula.
- Başlıklarda yuvarlak hatlı, Türkçe karakterleri destekleyen bir yazı tipi kullan. Gövde metninde okunaklı bir sistem fontu yeterli. Renkleri, boşlukları ve köşe yarıçaplarını CSS değişkenlerinde tut.
- Mobilde tek sütun, geniş ekranlarda en fazla iki akış sütunu. Detay ve formlar dar bir okuma alanında kalsın. Uzun soru ve seçenekler telefonda taşmadan satır kırsın.
- Formlarda görünür etiketler, klavyeyle erişim, belirgin odak ve dokunmaya uygun hedefler kullan. Seçili, hatalı ve tamamlanmış durumları renk yanında metin veya işaretle belirt.
- Akışı marka, eylem düğmeleri ve anket kartları etrafında kur. Oy verme, giriş ve anket kaydetme Django üzerinden çalışır. Küçük JavaScript eklemeleri seçenek alanlarını ve bağlantı kopyalamayı iyileştirir.

## 5. Teknik plan

- **Sunucu:** Python, Django, Django Templates, Django Forms, Django Auth, Django ORM ve veritabanı tabanlı oturumlar. Vercel ile uyumlu bir Python sürümü ve desteklenen Django LTS sürümü seç, bağımlılık sürümlerini sabitle.
- **Tarayıcı:** Aynı repo içinde HTML şablonları, düz CSS ve JavaScript. Ortak sayfa kabuğunu `base.html` ile paylaş. Django’nun varsayılan şablon kaçışını koru.
- **Veritabanı:** Supabase PostgreSQL, Django ORM ve Psycopg 3 üzerinden. Django üyelik ve oturum yönetimini üstlenir. Uygulama tablolarını Supabase Data API erişimine açma. Data API kullanılmıyorsa kapat. Tarayıcıya veritabanı bağlantı bilgisi gönderme.
- **Ortamlar:** Hızlı yerel çalışma için SQLite seçeneği sun. PostgreSQL ile bağlantı, migration, benzersizlik ve eşzamanlı oy davranışlarını ayrıca bir test veritabanında doğrula. Önizleme ve üretim verisini ayır.
- **Repo yapısı:** Django uygulaması repo kökünde `manage.py`, `config/`, `accounts/`, `polls/`, `templates/`, `static/`, `requirements.txt`, `.env.example` ve `.gitignore` ile kurulabilir. Dolu bir çalışma alanında mevcut dosyaları koru ve yeni proje için uygun bir alt klasör kullan. Vercel kök dizinini buna göre seç.
- **Ayarlar:** `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` ve `DATABASE_URL` sunucu ortamına aittir. `.env.example` yalnızca örnek değerler içerir. Üretim ve önizlemede eksik zorunlu ayarlar açık hata vermeli. Üretimde `DEBUG=False`, belirli host ve origin listeleri, HTTPS ve güvenli oturum/CSRF çerezleri kullan.
- **Vercel:** Django algılaması için `manage.py`, WSGI ve `STATIC_ROOT` ayarını kullan. Derlemede statik dosyaların toplandığını ve CDN üzerinden geldiğini kontrol et. Prototipte dosya yazmaya veya kalıcı yerel diske ihtiyaç duyma.
- **Bağlantı:** Vercel çalışma zamanında Supabase shared transaction pooler ile TLS kullan. Django’da `CONN_MAX_AGE=0` ve `DISABLE_SERVER_SIDE_CURSORS=True`, Psycopg 3 için `prepare_threshold=None` ayarla. Migration’ı hedef ortam açıkça seçiliyken ayrı bir adımda doğrudan bağlantıyla, IPv6 erişimi yoksa session pooler ile çalıştır. Migration için kullanılan bağlantıyı sunucu çalışma zamanı ayarından ayrı yönet.

## 6. Codex promptları

İlk mesajda bu dosyayı Codex’e ver. Aşağıdaki promptlardan birini çalıştır, fazın kabul kriterlerini kontrol et ve sonraki faza ayrı mesajla geç. Prototip için faz 1–4 yeterlidir.

### Faz 1 — Django kurulumu ve üyelik

> KARARSIZIM.md dosyasını oku ve yalnızca Faz 1’i uygula. Önce çalışma alanını incele, mevcut dosyaları koru ve Django projesini uygun dizinde kur. İlk migration’dan önce özel kullanıcı modelini ve AUTH_USER_MODEL ayarını ekle. Türkçe kayıt, e-posta ile giriş ve POST ile çıkış akışlarını, ortak HTML kabuğunu ve geçici ana sayfayı hazırla. SQLite ile yerel çalışma ve ortam değişkeni örneği ekle. Django check’i, migration’ları ve üyelik testlerini çalıştır. Uygulamanın nasıl başlatılacağını ve doğruladığın akışları bildir.

**Kabul:** Kullanıcı e-posta, kullanıcı adı ve parola ile kayıt olur; giriş ve çıkış yapar. Harf biçimi farklı tekrar kayıtlar engellenir. Başka bir siteye yönlendiren dönüş adresleri reddedilir. E-posta halka açık sayfalarda görünmez.

### Faz 2 — Genel akış, anket oluşturma ve oylama

> KARARSIZIM.md dosyasındaki kurallarla yalnızca Faz 2’yi uygula. Poll, PollOption ve Vote modellerini ve migration’larını ekle. Genel akışı, anket detayını, üyelere açık anket oluşturma formunu ve oy POST uç noktasını tamamla. Üye ve misafir için aynı oylama akışını, imzalı tarayıcı çerezini, benzersizlik kısıtlarını ve sonuç hesaplamasını uygula. Formları temel HTML ile çalışır durumda bırak. Sayfalama, yetki, form doğrulama, sonuçlar ve tekrar oy davranışı için odaklı testleri çalıştır. PostgreSQL testi için erişim mevcutsa eşzamanlı oylamayı orada da doğrula ve sonucunu bildir.

**Kabul:** Misafir akışı ve detayları görür, oy verir ve sonuçları okur. Üye 2–5 geçerli seçenekle anket yayınlar. Bir veya altı dolu seçenek, tekrar eden seçenek ve başka ankete ait oy seçimi reddedilir. Boş bırakılan isteğe bağlı alanlar seçenek sayılmaz. Arka arkaya veya eşzamanlı tekrar oy toplamı artırmaz. Girişten sonra aynı tarayıcıdaki misafir oyu tanınır. Sıfır oyda sonuç hesabı hatasızdır.

### Faz 3 — Görsel tasarım ve kullanılabilirlik

> KARARSIZIM.md dosyasındaki arayüz kararlarını kullanarak yalnızca Faz 3’ü uygula. Akış, detay, anket formu ve üyelik ekranlarına mobil öncelikli Türkçe görsel tasarım uygula. CSS’i ortak değişkenlerle düzenle. İki ile beş seçenek arasında çalışan seçenek ekleme ve kaldırma ile bağlantı kopyalama davranışını düz JavaScript ile ekle. JavaScript kapalı akışları koru. En az bir dar mobil ve bir masaüstü genişliğinde kayıt, anket açma, misafir oy verme ve sonuç görme akışlarını kontrol et. Klavye odağını, uzun metinleri ve hata durumlarını da doğrula.

**Kabul:** Mobil ekranda yatay taşma yoktur. Boş akış, ilk oy, daha önce oy verilmiş anket ve form hatası anlaşılır görünür. Seçim, hata ve sonuçlar metinle de anlaşılır. JavaScript kapalıyken üyelik, anket oluşturma ve oy verme çalışır.

### Faz 4 — Supabase ve Vercel önizlemesi

> KARARSIZIM.md dosyasını esas alarak yalnızca Faz 4’ü uygula. Güncel resmi Django, Supabase ve Vercel belgeleriyle sürüm ve dağıtım ayarlarını doğrula. PostgreSQL yapılandırmasını, ayrılmış önizleme ortamını ve Vercel statik dosya ayarlarını hazırla. Erişim ve hedef önizleme projesi mevcutsa migration’ları ayrı bağlantıyla çalıştır, Vercel önizlemesini yayınla ve uçtan uca dene. Üretime geçiş ayrıca istenir. Çalıştırdığın kontrolleri, önizleme adresini ve erişim eksikliği nedeniyle doğrulayamadığın noktaları bildir.

**Kabul:** Önizlemede stil ve JavaScript dosyaları yüklenir. Kayıt ve oturum PostgreSQL üzerinde kalıcıdır. Üye anket oluşturur, ayrı bir tarayıcı oturumundaki misafir oy verir ve tekrar gönderimde toplam artmaz. Gizli bilgiler istemciye görünmez ve deployment güvenlik kontrolü çalıştırılır.

## 7. Teknik kaynaklar

- Vercel’in Django algılaması ve statik dosya desteği. [Django Hello World](https://vercel.com/templates/python/django-hello-world)
- Supabase bağlantı türleri ve transaction pooler ayarları. [Connect to your database](https://supabase.com/docs/guides/database/connecting-to-postgres)
- Django özel kullanıcı modeli ve ilk migration kuralı. [Customizing authentication](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/)
- Django PostgreSQL ayarları ve transaction pooling ile sunucu tarafı cursor davranışı. [Databases](https://docs.djangoproject.com/en/5.2/ref/databases/)
