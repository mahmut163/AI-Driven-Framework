# agentic-qa-demo

Agent tabanlı test otomasyonunun, orta büyüklükte bir ekibin kullanabileceği yapıda uçtan uca örneği. **Test üreten, koşan, hatayı sınıflayan, kırılan locator'ı onaran ve rapor yazan** agent'ları ve bu agent'ların **nasıl ölçüldüğünü (eval)** gösterir.

| Agent | Görevi | Kod |
|---|---|---|
| Test üretici | User story → Playwright testleri | `qa_agents/agents/generator` |
| Analiz (triage) | Başarısız testi sınıflar: `locator_changed` / `product_bug` / `flaky` | `qa_agents/agents/triage` |
| Self-healing | Değişen locator'ı page object'te düzeltmeyi önerir | `qa_agents/agents/healer` |
| Rapor | Koşu sonucunu özetler | `qa_agents/agents/reporter` |
| Keşif (explorer) | Bir ekranı browser-use ile gerçek tarayıcıda keşfeder; bulduklarını kapsam haritası, envanter ve bilinen bug'larla karşılaştırır | `qa_agents/agents/explorer` |

Kurallar ve konvansiyonlar için: **[CONTRIBUTING.md](CONTRIBUTING.md)** · AI kod asistanları için kısa kural seti: **[AGENTS.md](AGENTS.md)**

**Dil:** Kod, test adları, yorumlar, loglar, raporlar, prompt'lar ve story'ler İngilizcedir; ekip dokümanları (README, CONTRIBUTING) Türkçedir. Uygulamanın kendi metinleri (ör. yerel demo mağazanın Türkçe mesajları) olduğu gibi `data/messages.ts`'te durur.

## Hedefler

| Hedef | Nedir | Ne gösterir |
|---|---|---|
| `shopdemo` (varsayılan) | Projeyle gelen yerel mağaza: `app/v1` doğru, `app/v2` bilerek bozuk | Tüm döngü: test üretme, self-heal, bug tespiti |
| `toolshop` | [practicesoftwaretesting.com](https://practicesoftwaretesting.com), test pratiği için yayınlanmış gerçekçi hırdavat mağazası (Angular + API) | Gerçek bir e-ticaret akışı: arama, sepet, iş kuralı, 4 adımlı ödeme, fatura. `--env with-bugs` ile bilerek hata konmuş sürüm |

## Kurulum

Python 3.9+ ve Node.js 18+ (admin yetkisi gerekmez):

```bash
npm install
npx playwright install chromium              # Firefox/WebKit için: npx playwright install firefox webkit
copy .env.example .env                       # sonra .env'deki test hesaplarını doldurun (macOS/Linux: cp)
```

**Test hesapları ve sırlar `.env`'de durur, kodda şifre yoktur.** `.env` git'e girmez; repodaki `.env.example` her değişkeni açıklar. CI'da aynı değişkenler Jenkins Credentials / GitHub Secrets'tan gelir. Bir değişken eksikse testler başlamadan adını söyleyerek durur.

## Günlük kullanım

```bash
# Agent pipeline'ı
npm run agents                                             # yerel demo, statik koşucu (tarayıcısız, hızlı)
npm run agents -- --runner playwright --headed             # gerçek tarayıcı
npm run agents -- --runner playwright --app v1             # demonun doğru sürümü: 10/10 geçer
npm run agents -- --runner playwright --tag smoke          # sadece kritik yol
npm run agents -- --runner playwright --browsers chromium,firefox
npm run agents -- --target toolshop --headed --story purchase --slow-mo 1000
npm run agents -- --target toolshop --headed                # gerçekçi mağaza
npm run agents -- --target toolshop --env with-bugs         # aynı mağazanın bilerek bozulmuş sürümü
npm run agents -- --runner playwright --promote            # onaylanan testleri/düzeltmeleri repoya aktar

# Repoya alınmış testleri doğrudan koşmak (agent'sız; CI pipeline'ı da bunu yapar)
npm run test:toolshop                                           # toolshop: bütün testler (UI + API)
npm run test:toolshop:api                                       # sadece REST API testleri (tarayıcısız, ~1 dk)
npm run test:toolshop:ui                                        # sadece arayüz testleri
npm run test:toolshop:e2e                                       # uçtan uca kullanıcı yolculukları (@e2e)
npm run test:toolshop:isolation                                 # bağımsızlık kontrolü: her test 2 kez, 4 worker
npm run test:toolshop:smoke                                     # sadece kritik yol
npm run test:toolshop:regression
npm run test:toolshop:headed                                    # tarayıcıyı görerek
npm run test:toolshop:with-bugs                                 # bilerek bozulmuş ortam
npm run test:toolshop:all-browsers                              # Chromium + Firefox + WebKit
npm run test:toolshop -- login                                  # sadece adı "login" geçen dosyalar
npm run test:toolshop -- --workers=3 --headed                   # -- sonrası her şey Playwright'a gider
npm run test:shopdemo                                           # yerel demo mağaza
npm run report:toolshop                                         # son HTML rapor (shopdemo: npm run report)
npm run inventory:toolshop                                      # ekran envanteri: yakala + onaylı baseline ile karşılaştır
npm run inventory:toolshop:accept                               # son yakalamayı yeni baseline yap (git'te incele)
npm run explore:toolshop -- --list                              # keşfedilebilir ekranlar
npm run explore:toolshop -- --screen register                   # bir ekranı keşfet (anthropic modunda browser-use)
npm run explore:toolshop -- --screen register --dry-run         # tarayıcıya verilecek görevi göster

# Kalite
npm run test:framework                                          # framework birim testleri (qa_agents/tests/)
npm run evals                                                 # agent'ları altın setlere karşı ölç
npm run check                                                   # TypeScript + ESLint + Prettier

# Ortam ve metrikler
npm run precheck -- --target toolshop                          # site teste hazır mı? (0: hazır, 1: koşma)
npm run metrics -- --target shopdemo                           # son koşulardan flaky / trend / en yavaş testler
```

Hedef ve ortam npm script'inin adında: `set QA_TARGET=...` yazmaya gerek yok, komutlar Windows/macOS/Linux'ta aynı çalışır (`test-support/run.mjs`). `--auto-approve` sadece demo içindir.

## Mimari

```
(Uzak hedef) Ortam ön kontrolü ─► Story'ler ─► Test üretici ─► Kontrol kapısı ─► Koşucu ─┐
                                                                                        │
   ┌────────────────────────────────────────────────────────────────────────────────────┘
   ▼
Aynı kök nedene sahip hatalar gruplanır. Her grup ÖNCE kurala göre sınıflanır:
   ortam (site/tarayıcı yok)     ─► koşu durur, self-heal ve bug yok, çıkış kodu 3
   test verisi (409, kilitli test hesabı) ─► insana bırakılır
   locator / uygulama / belirsiz ─► Analiz agent'ı (kuralın izin verdiği kararlar içinde):
        locator değişti ─► Self-heal ─► Kontrol kapısı (tek eleman, tek satır) + onay ─► tekrar koş
        gerçek hata     ─► Bug kaydı + kanıt paketi (aynı hata için ikinci kayıt açılmaz)
        flaky           ─► tekrar koş
Bir turda kod değişmediyse dur ─► Rapor (md + json) ─► (--promote) onaylananları repoya aktar
```

### Agent'lara karşı güvenlik kuralları

DCAgentAutomationProject'te sahada oturmuş kurallar; agent'ın yanlış kararının zararını sınırlar.

| Kural | Nerede | Neden |
|---|---|---|
| Önce kural, sonra AI: ortam → test verisi → locator → uygulama | `qa_agents/core/failure_rules.py` | Site çökükken her test "eleman yok" der; sıra yanlışsa sağlam testler "düzeltilir" |
| Kural "locator" demediyse AI da diyemez | `failure_rules.guard` | Self-heal'in kapısını sadece deterministik kural açar |
| Düşük güvenli karar uygulanmaz | `pipeline.triage_min_confidence` | Emin olunmayan karar insana gider |
| Self-heal: yeni locator sayfada **tek** eleman, **tek** satır değişiklik | `qa_agents/core/quality_gates.py` | Yanlış elemana bağlanan "düzeltme" sessizce yanlış geçer |
| Üretilen testte TODO, sadece body kontrolü, `as any`, XPath, secret loglama yok | `qa_agents/core/quality_gates.py` | Hiçbir şey kanıtlamayan ya da açık bırakan test reddedilir |
| Sayfa hata kodu dönerse (404/5xx) test hemen "ortam" hatasıyla durur | `ui-tests/shared/base.page.ts` | 404 sayfası "eleman yok" gibi görünüp yanlış self-heal/bug üretmez |
| Rapor agent'ının sayıları gerçek sonuçla karşılaştırılır; tutmazsa gerçek sayılar kullanılır | `pipeline._verified_summary` | İnsanların okuduğu raporda agent'ın hesap hatası olmaz |
| Gizli bilgi maskeleme | `qa_agents/core/mask.py`, `test-support/shared/mask.ts` | Token/parola trace, rapor, bug ve kanıta sızmaz |
| Bug başına kanıt paketi | `qa_agents/tools/evidence.py` → `output/reports/evidence/<hedef>/<BUG>/` | test-results silinse de bug'ın trace, ekran görüntüsü ve videosu kalır |
| Her makine çıktısında `schemaVersion` / `producer` / `generatedAt` | `qa_agents/core/contracts.py` | Hangi dosyayı kim, ne zaman, hangi biçimle üretti belli |

### Raporlama ve gözlemlenebilirlik

| Ne | Nerede | Ne işe yarar |
|---|---|---|
| Koşu raporu | `output/reports/report_<hedef>_<zaman>.md` + `.json` | Testler, self-heal'ler, bug'lar, insan incelemesi gereken hatalar, bulgular |
| Bulgular (testi düşürmez) | `ui-tests/shared/test-base.ts` | Sayfadaki JS hataları, console.error ve 5xx yanıtlar raporda "manuel kontrol" listesine girer |
| Koşu arşivi | `output/reports/runs/<hedef>/*.json` | Her gerçek koşunun kompakt kaydı (`test-support/shared/reporters/run-archive.reporter.ts`) |
| Kalite metrikleri | `npm run metrics` → `output/reports/metrics_<hedef>.md` | Flaky testler, sürekli kalanlar, başarı trendi, en yavaş testler |
| Koşu başına çıktı | `output/test-results/<hedef>/<koşu-id>/` (son 20 koşu tutulur) | Aynı anda koşan iki komut birbirinin trace'ini silmez |

### Test senaryoları (manuel test case)

Her otomatik testin arkasında, bir test uzmanının elle de izleyebileceği bir senaryo vardır: `test-design/<hedef>/scenarios/<ID>.json` (asıl kaynak, `aqd-scenario/v1`) + aynı içerikten üretilen `<ID>.md` + hedef başına `INDEX.md`.

- İçerik: story ve kabul kriteri, tip (positive/negative), öncelik (P1–P3), etiketler, ön koşullar, test verisi, adım adım **aksiyon → otomasyondaki karşılığı (page object) → beklenen sonuç**, cleanup, açık sorular.
- İzlenebilirlik: story → kabul kriteri → senaryo → otomatik test. Senaryonun `title`'ı testin adıyla birebir aynıdır.
- Bug açılınca senaryo kanıt paketine `scenario.md` olarak girer ve raporda bug satırında gösterilir: bug'ı açan kişi manuel tekrar adımlarını da verir.
- `.md` elle düzenlenmez: `.json` değişir, `npm run scenarios` çalışır.
- `npm run scenarios:check` (CI ve birim testi): JSON sözleşmeye uygun mu, `.md`'ler güncel mi, her testin senaryosu ve her senaryonun testi var mı, `@smoke` etiketi testle aynı mı.

### Ekran envanteri ve kapsam haritaları

Her ekranın kullanıcıya sunduğu her şey (başlıklar, alanlar ve etiketleri, liste seçenekleri, butonlar, linkler, yardım metinleri, test id'leri) tarayıcıda toplanır ve JSON olarak yazılır. Bu yakalama onaylı baseline ile karşılaştırılır. LLM kullanılmaz: aynı sayfa her seferinde aynı dosyayı verir. Böylece "sayfada yeni bir alan var ama haritada ve testte yok" türü boşluklar kendiliğinden görünür.

- Yakalama: `ui-tests/shared/inventory.ts` (toplayıcı) + `ui-tests/toolshop/inventory/screens.inventory.ts` (her ekranı müşterinin gördüğü duruma getiren tarifler). `--layer=inventory` ile koşar, test koşularına hiç girmez.
- Ürün adları, fiyatlar, marka ve kategori listeleri, ürün kartları gibi paylaşımlı sitenin verisi toplanmaz (`volatile`): fark çıkarsa ekranın kendisi değişmiştir.
- Karşılaştırma: `python -m qa_agents.cli.inventory diff <hedef>` → `output/inventory/<hedef>/report.md`. Her ekran için eklenen, kaybolan ve değişen öğeleri listeler. Ayrıca hiçbir page object'in ya da testin bulmadığı test id'lerini yazar: kapsam haritası için yapılacaklar listesi. `--strict` ile fark varsa CI'da kırmızı olur.
- Baseline: `test-design/<hedef>/inventory/*.json` (commit'lenir). Fark bilinçli bir değişiklikse önce kapsam haritası (`test-design/<hedef>/coverage/*.md`) ve testler güncellenir, sonra `npm run inventory:<hedef>:accept` çalıştırılır ve değişiklik git'te incelenir.
- Kapsam haritaları (`test-design/<hedef>/coverage/*.md`) her ekranda neyin test edildiğini (covered), neyin bilinçli olarak dışarıda bırakıldığını ve nedenini, bilinen bug'ları ve bulguları tutar.

### Keşif agent'ı (explorer, browser-use)

Envanter ekranda *ne olduğunu* söyler, keşif agent'ı ise ekranın *nasıl davrandığını* dener. İki adımı vardır:

1. **Gezinme (browser-use):** Bir dil modeli gerçek tarayıcıda ekranı müşteri gibi kullanır: geçerli, boş, yanlış ve sınırdaki değerleri dener; mesajları, renkleri ve kapalı butonları not eder. Sonunda yaptıklarını ve yanlış görünenleri (adımlar + kanıt) JSON olarak döner. Sadece `anthropic` modunda çalışır; `browser-use` paketi (`requirements-explorer.txt`) ve `ANTHROPIC_API_KEY` gerekir.
2. **Analiz (`ExplorerAgent`):** Bu raporu ekranın envanteri, kapsam haritası ve bilinen bug'larla karşılaştırır: kapsam boşlukları, yeni şüpheli bug'lar, zaten bilinenler, önerilen senaryolar. Diğer agent'lar gibi eval'la ölçülür (`qa_agents/evals/datasets/explorer.jsonl`).

Mock modda tarayıcı açılmaz: gezinme adımının yerini onaylı envanter alır, analiz mock politikasıyla çalışır. Bu yüzden boru hattı ve testleri anahtarsız her yerde koşar.

**Güvenlik kuralları** (`qa_agents/agents/explorer/guard.py`): Tarayıcı sadece izinli alan adlarını açar; bu kuralı browser-use kütüphanesi uygular. Modele hiçbir hesap bilgisi verilmez, demo hesaplarla giriş yapması ve hesap açması yasaktır. Sipariş, ödeme ve mesaj gönderme butonlarına basmaz. Koşu bitince geçmişi denetlenir. Kural ihlali varsa rapor en üstte uyarır ve komut 1 ile biter. Denetim bir eylemi geri alamaz, sadece görünür kılar. Bu yüzden keşfe sadece ödeme içermeyen ziyaretçi ekranları açıktır (`settings.json` → `targets.toolshop.explore.screens`).

Çıktı: `output/exploration/<hedef>/<ekran>.json` + `.md`. Rapor kendiliğinden teste dönüşmez. Bir kişi inceler, kapsam haritasını günceller, senaryoları ve testleri her zamanki gibi yazar. Nadiren çalıştırılır: yeni bir modül geldiğinde ya da envanter bir değişiklik raporladığında. Her gece çalıştırılmaz.

### Test katmanları

| Katman | Örnek | Neden |
|---|---|---|
| Page object | `cartPage.applyCoupon(kod)` | Locator ve eylemler tek yerde; ekran değişince tek dosya değişir |
| Component | `productDetailPage.header.cartCount` | Header gibi tekrar eden parçalar bir kez yazılır |
| Fixture | `async ({ loginPage, cartPage }) =>` | Testte `new` yok; kurulum ve temizlik tek yerde |
| Yanıt vermeyen API | `ui-tests/shared/test-base.ts`, `playwright_runner.py`, `core/failure_rules.py` | Test düştüğünde hâlâ cevap bekleyen (5 sn+) ya da ağda kopan API istekleri raporda `API did not answer: POST /users/register got no answer in 31 s` diye yazılır; triage bunu ürün hatası değil ortam sorunu sayar |
| Veri sıfırlama koruması | `settings.json` → `targets.toolshop.data_reset`, `test-support/run.mjs`, `qa_agents/tools/precheck.py` | Toolshop verisini her saat başı yeniden yüklüyor (ID'ler değişir, yarım kalan sepet/sipariş bozulur). Koşu xx:58–xx:02 arasına denk gelirse başlamadan önce sıfırlamanın bitmesini bekler. Atlamak için `QA_IGNORE_DATA_RESET=1` |
| Test bağımsızlığı | `fullyParallel`, `shared_session: false`, `npm run test:toolshop:isolation` | Testler paralel ve karışık sırada koşar; her test kendi hesabını ve sepetini getirir. Ortak demo hesap kilitlense bile sadece giriş testleri etkilenir |
| Oturum paylaşımı (sadece yerel shopdemo) | `setup/auth.setup.ts` → `output/auth/<hedef>.json` | Giriş bir kez yapılır; her test yeniden giriş yapmaz |
| Durum hazırlama | `seedCart(page, [...])` | Kupon testi sepete ekleme butonuna bağımlı değil; hızlı ve tek bir şeyi test eder |
| API ile test verisi | `newCustomer` fixture'ı → `test-support/toolshop/api/toolshop-api.ts` | Test edilen akış arayüzden, hazırlık API'den: kilitlenme testi kendi hesabını ~0.3 sn'de açar, kayıt formu kırılırsa giriş testleri yanlış sebeple kalmaz |
| Veri kurucusu | `buildCheckoutDetails({ cardNumber: '' })` | Geçerli varsayılan + sadece testin önemsediği alan |
| Test verisi | `products.headphones.price` | Sabit değer yok; beklenen tutarlar hesaplanır |
| Etiketler | `@smoke`, `@regression` | PR'da hızlı alt küme, gecede tam set |

**Hata anındaki gerçek sayfa:** Bir test kaldığında `ui-tests/shared/test-base.ts` sayfanın HTML'ini rapora ekler. Analiz ve self-heal agent'ları bu gerçek DOM'a bakar.

**Agent değişiklikleri repoya kendiliğinden girmez:** Agent'lar `output/workspace/` kopyasında çalışır (her pipeline koşusunda sıfırdan oluşturulur). `--promote` ile sadece izinli klasörlerdeki (`specs`, `pages`, `components`) değişiklikler, onaydan sonra `ui-tests/`'ye kopyalanır; ardından `git diff` ile normal bir değişiklik gibi incelenir.

## Klasör yapısı

Kökte beş ana bölüm var; her biri tek bir soruya cevap verir. **Kaynaklar kendi klasöründe, çalışırken oluşan her şey `output/` altında.** `output/` ve `.env` git'e girmez.

```
agentic-qa-demo/
│
├── qa_agents/                ← YAPAY ZEKÂ TARAFI (Python, tek paket, sadece standart kütüphane)
│   ├── agents/               dört agent: generator (test yazar), triage (hatayı sınıflar),
│   │                         healer (kırılan locator'ı onarır), reporter (özet yazar) + prompt'ları
│   ├── orchestrator/         pipeline: üret → koş → sınıfla → onar → raporla   (npm run agents)
│   ├── llm/                  Claude istemcisi: mock ya da gerçek model (config: llm.mode)
│   ├── evals/                agent'ların ölçümü: altın setler, puanlayıcılar, LLM hakem   (npm run evals)
│   ├── core/                 ortak modeller, hata sınıflandırma kuralları, ayarlar, kalite kapıları
│   ├── tools/                agent'ların araçları: koşucular, bug kaydı, workspace, kanıt paketi
│   ├── cli/                  yardımcı komutlar: precheck, metrics, scenarios, migrate
│   └── tests/                bu paketin birim testleri   (npm run test:framework)
│
├── ui-tests/<hedef>/         ← ARAYÜZ TESTLERİ (Playwright, tarayıcı)            npm run test:<hedef>:ui
│   ├── CONTEXT.md            test üretici agent'a verilen proje bağlamı
│   ├── pages/ components/    page object'ler ve tekrar eden parçalar
│   ├── fixtures/             page object'leri ve veri fixture'larını (newCustomer, seedCart…) testlere verir
│   ├── support/              tarayıcıya bağlı yardımcılar (oturum/sepet yerleştirme, karşılaştırma seçimi)
│   ├── setup/                ortak oturum hazırlığı (sadece shared_session: true olan hedefler, ör. shopdemo)
│   └── specs/                testler (*.spec.ts)
│   (ui-tests/shared/: BasePage, BaseComponent, test tabanı)
│
├── api-tests/<hedef>/        ← REST API TESTLERİ (Playwright request, tarayıcı yok)  npm run test:<hedef>:api
│   ├── endpoints.ts          test edilen uç noktalar
│   ├── api-messages.ts       durum kodları ve API'nin döndürdüğü mesajlar
│   ├── payloads.ts           istek gövdeleri (test-support'taki aynı test verisinden)
│   ├── fixtures.ts           api (ham istemci), setup (hazırlık), customer (yeni e2e müşteri + token)
│   └── specs/                testler: auth, register, products, carts, payment, invoices
│
├── test-support/             ← İKİ KATMANIN ORTAK KODU   import: '@test-support/<hedef>/data/rules'
│   ├── <hedef>/data/         test verisi, iş kuralları, ekran mesajları, bilinen hatalar
│   ├── <hedef>/api/          test verisi hazırlayan API istemcisi (hesap, sepet…)
│   ├── <hedef>/support/      saf yardımcılar (para, tarih, metin, sıralama)
│   ├── shared/               .env yükleyici, maskeleme, koşu arşivi reporter'ı, eski koşuları temizleme
│   └── run.mjs               npm run test:<hedef> komutlarının başlatıcısı
│
├── test-design/<hedef>/      ← TEST TASARIMI (insan okur, gözden geçirir)
│   ├── stories/              gereksinim: user story + kabul kriterleri (test üreticinin girdisi)
│   │   └── api/              API testlerinin story'leri (elle yazılır; üretici bunları okumaz)
│   └── scenarios/            manuel test case: <ID>.json (kaynak) + <ID>.md + INDEX.md; test başına bir tane
│
├── config/                   ← AYARLAR
│   ├── settings.json         hedefler, ortamlar, API adresleri, yollar, tarayıcılar, zaman aşımları, eval eşikleri
│   └── pages/<hedef>.json    sayfa ve component kaydı (agent'lar ve statik koşucu için)
│
├── app/                      ← yerel demo mağaza (shopdemo): v1 doğru, v2 bilerek bozuk
│
├── output/                   ← ÇIKTILAR (git'e girmez, silinebilir)
│   ├── auth/                 kaydedilen oturumlar
│   ├── state/<hedef>/        pipeline hafızası: bug kayıtları, test geçmişi
│   ├── test-results/         koşu başına trace, ekran görüntüsü, video
│   ├── playwright-report/    HTML raporlar   (npm run report:toolshop)
│   ├── reports/              koşu raporları, JUnit, kanıt paketleri, koşu arşivi, metrikler
│   ├── traces/               agent çağrılarının izleri
│   ├── eval-results/         eval sonuçları
│   └── workspace/            agent'ların çalışma kopyası (her pipeline koşusunda sıfırlanır)
│
├── .env.example              ortam değişkenleri şablonu → .env'e kopyalanır (hesaplar, API anahtarı)
├── package.json              bütün komutlar: npm run test:toolshop, agents, evals, test:framework…
├── playwright.config.ts      Playwright ayarı (config/settings.json'dan okur)
├── Dockerfile  Jenkinsfile   CI/CD; docker-compose.yml ve .github/workflows/ alternatifleri
├── AGENTS.md                 AI kod asistanları için kurallar
└── CONTRIBUTING.md           ekip kuralları ve konvansiyonlar
```

Bütün yollar `config/settings.json` → `paths` içinde tanımlıdır; Python ve Playwright tarafı aynı yerden okur. Eski düzende bir kopyanız varsa `npm run migrate` neyin taşınacağını gösterir, `npm run migrate -- --apply` uygular (çıktılar silinmez, `output/` altına taşınır).

## CI/CD

Standart kurumsal düzen: tek bir Docker imajı, bu imajda koşan bir pipeline ve aşamalı kalite kapıları.

| Dosya | Görevi |
|---|---|
| `Dockerfile` | Node + Python + Playwright tarayıcıları. Geliştirici makinesi, Jenkins ve diğer CI'lar aynı ortamı kullanır |
| `Jenkinsfile` | Ana pipeline (declarative). Ajan imajını `Dockerfile`'dan kendisi oluşturur |
| `docker-compose.yml` | Aynı imajla yerelde koşmak için |
| `.github/workflows/ui-tests.yml` | GitHub Actions kullanan ekipler için aynı aşamalar |

**Pipeline aşamaları**

```
Kurulum (npm ci)
  └─► Kalite kapısı (paralel): TypeScript + ESLint + Prettier │ framework birim testleri
        └─► Agent eval (sonuç artifact olarak saklanır)
              └─► UI testleri (paralel matris): shopdemo │ toolshop
                    ├─► Ortam ön kontrolü (site kapalıysa testler koşmaz)
                    ├─► Playwright
                    └─► Flaky / trend metrikleri
                          └─► Yayın: JUnit, HTML rapor, ekran görüntüleri, trace'ler, metrikler (artifact)
                         └─► Başarısızlıkta bildirim (e-posta / Slack / Teams; Jenkinsfile'da örnekli)
```

| Tetikleyici | Test seti | Tarayıcılar |
|---|---|---|
| Pull request | `@smoke` | Chromium |
| Gece (cron) | `@regression` | Chromium, Firefox, WebKit |
| Elle (Build with Parameters) | Seçilen: hedef, set, tarayıcılar | Seçilen |

**Jenkins'e kurulum:** Docker yüklü bir Linux ajanı ve Pipeline, Docker Pipeline, JUnit eklentileri gerekir. Yeni bir *Multibranch Pipeline* işi oluşturup bu repoyu gösterin; Jenkinsfile kendiliğinden bulunur. `npm install` sonrasında oluşan `package-lock.json` dosyasını commit edin; imaj ve `npm ci` bu dosyaya dayanır.

**Docker ile yerelde:**

```bash
docker compose build
docker compose run --rm qa                                                   # smoke
docker compose run --rm qa npm run test:toolshop:regression
docker compose run --rm qa npm run agents -- --runner playwright --auto-approve
```

Pipeline **repoya alınmış** testleri koşar. Agent'ların ürettiği testler önce `--promote` ile repoya alınır ve normal bir değişiklik gibi incelenip commit edilir. Pipeline içinde agent'lar repoyu değiştirmez.

## Yerel demo senaryosu

| v2'deki değişiklik | Türü | Beklenen yol |
|---|---|---|
| Giriş butonu `#login-btn` → `#signin-btn` | Locator değişti | Self-heal |
| Hesap kilitleme uyarısı silindi | Gerçek bug (eleman yok) | Bug kaydı |
| Sepete ekle butonu `#add-to-cart` → `#add-to-basket` | Locator değişti | Self-heal |
| INDIRIM10 sadece ilk ürünün birim fiyatına uygulanıyor | Gerçek bug (değer yanlış) | Bug kaydı |

Playwright koşucusuyla: 1. turda oturum hazırlığı giriş butonunda kalır ve bağımlı testler atlanır. 2. turda kalan sorunlar ortaya çıkar. 3. turda 10 testten 8'i geçer ve 2 bug açılır. Statik koşucu yanlış hesaplanan indirimi göremez; sadece "eleman var mı" diye bakar.

## Mock modu ve bilerek bırakılmış zayıflıklar

Varsayılan LLM modu `mock`: model çağrılmaz, her agent'ın `mock.py` dosyası çalışır. Eval'in yakalaması için birer zayıflık bilerek konuldu:

| Agent | Zayıflık | Yakalayan vaka |
|---|---|---|
| generator | Tanımadığı kriter için assertion'sız test yazar | `gen-003` |
| triage | Test geçmişine bakmaz | `tri-005` |
| healer | Görünen metne bakmadan ilk benzer butonu seçer | `heal-003` |
| reporter | Atlanan testleri geçmiş sayar | `rep-003` |
| explorer | Bilinen bug'ı anlamdan değil kelime örtüşmesinden tanır; başka kelimelerle anlatılan bilinen bug'ı yeni sanar | `exp-004` |

## Gerçek modele geçmek

1. API anahtarı: platform.claude.com → API keys → Create key. Kredi bakiyesi gerekir.
2. `setx ANTHROPIC_API_KEY "..."` ve terminali yeniden açın. Anahtarı hiçbir yere yapıştırmayın.
3. `config/settings.json` → `llm.mode`: `"anthropic"`.
4. Önce küçük deneyin: `npm run evals --agent triage --trials 1`

## Prompt iyileştirme döngüsü

1. `npm run evals --agent triage` ile mevcut skoru alın.
2. Başarısız vakaların trace'lerini okuyun (`output/traces/`).
3. `prompt_v1.md`'yi `prompt_v2.md` olarak kopyalayın ve **tek** bir değişiklik yapın.
4. `config/settings.json` → `prompt_versions.triage`: `"v2"`; tekrar ölçün.
5. Skor arttıysa ve "REGRESSION vs the previous run: none" yazıyorsa tutun.

Page object'ler veya demo sayfaları değişirse: `python -m qa_agents.cli.build_eval_datasets`

## Yeni bir hedef eklemek

1. `config/settings.json` → `targets`: `base_url`, `test_id_attribute`, `bug_project_key`, yerel değilse `"local_app": null`. Birden çok ortamı varsa (test, staging, prod) `environments` sözlüğü; seçim `--env` / `QA_ENV` ile.
2. `ui-tests/<hedef>/`: `pages/`, `components/`, `fixtures/index.ts` (`../../shared/test-base`'den türer), `support/`, `setup/auth.setup.ts`, `specs/.gitkeep`, `CONTEXT.md`. Test verisi ve saf yardımcılar `test-support/<hedef>/data/` ve `support/` altına; API'si varsa istemcisi `test-support/<hedef>/api/`, API testleri `api-tests/<hedef>/specs/`.
3. `config/pages/<hedef>.json`, `test-design/<hedef>/stories/*.json` ve her test için `test-design/<hedef>/scenarios/<ID>.json` (ardından `npm run scenarios`).
4. Mock modda denemek için `qa_agents/agents/generator/templates/<hedef>.py` (gerçek modelde `CONTEXT.md` yeterli).
5. `npm run test:framework` ve `npm run check`.

## Eski sürümden geçiş

```bash
npm run migrate                                 # neyin taşınıp silineceğini listeler
npm run migrate -- --apply                      # uygular
npm install                                     # yeni geliştirme paketleri (ESLint, Prettier)
```
