# Katkı rehberi

Bu proje hem insanların hem agent'ların test yazdığı bir yapıdır. Aşağıdaki kurallar ikisi için de geçerlidir; statik koşucu, birim testleri ve lint bu kurallara dayanır.

## Klasörler

| Klasör | Ne konur | Ne konmaz |
|---|---|---|
| `ui-tests/<hedef>/pages/` | Sayfa başına bir sınıf: locator alanları + o sayfadaki eylemler | Assertion, test verisi |
| `ui-tests/<hedef>/components/` | Birden fazla sayfada tekrar eden parçalar (header, ürün kartı) | Sayfaya özel şeyler |
| `ui-tests/<hedef>/fixtures/` | Page object'leri testlere veren fixture'lar | İş mantığı |
| `test-support/<hedef>/data/` | Test verisi, iş kuralları, kullanıcıya gösterilen mesajlar, veri kurucuları | Locator, sayfa kodu |
| `test-support/<hedef>/api/` | Test verisi hazırlayan API istemcisi (hesap, sepet, favori…). Onu kullanan fixture'lar (`newCustomer`) `ui-tests/<hedef>/fixtures/` içinde | Doğrulama; test edilen akış |
| `test-support/<hedef>/support/` | Sayfadan bağımsız saf yardımcılar (`formatPrice`, `cardExpiry`) | Tarayıcı, sayfa kodu |
| `ui-tests/<hedef>/support/` | Tarayıcıya bağlı yardımcılar: durum yerleştirme (`seedCart`, `plantSessionToken`) | Saf hesaplama (o `test-support`'a) |
| `ui-tests/<hedef>/setup/` | Koşu başına bir kez çalışan hazırlık (oturum) | Test senaryosu |
| `test-design/<hedef>/stories/` | User story ve kabul kriterleri (test üreticinin girdisi) | Test adımları |
| `test-design/<hedef>/scenarios/` | Her test için manuel test case: `<ID>.json` (kaynak) + üretilen `<ID>.md` | Elle düzenlenmiş `.md` |
| `ui-tests/<hedef>/specs/` | Testler. Sadece senaryo: ne yapılır, ne beklenir | Locator, sabit değer |
| `api-tests/<hedef>/` | REST API testleri: durum kodu, gövde, iş kuralı, yetki. Test verisi `test-support/<hedef>/data`'dan import edilir | Tarayıcı, page object |
| `ui-tests/shared/` | Tüm hedeflerin UI tabanı (`BasePage`, `BaseComponent`, `test-base`) | Hedefe özel kod |
| `test-support/shared/` | Katmanlardan bağımsız altyapı: `.env` yükleyici, maskeleme, reporter, `run.mjs` | Test, sayfa kodu |
| `qa_agents/tests/` | Framework'ün Python birim testleri | Playwright testleri |
| `.env` (git'e girmez) | Test hesapları, şifreler, API anahtarları. Şablon: `.env.example` | Koda yazılmış şifre |
| `output/` (git'e girmez) | Koşunun ürettiği her şey: rapor, trace, oturum, bug kayıtları, agent workspace | Elle düzenlenen dosya |

## Page object ve component kuralları

```ts
export class CartPage extends BasePage {
  protected readonly path = '/cart/';

  readonly header = new HeaderComponent(this.page);          // component: alan olarak
  readonly total = this.page.getByTestId('total');            // locator: alan olarak, tek satırda
  readonly checkoutButton = this.page.locator('#checkout');

  async proceedToCheckout(): Promise<void> {                  // eylem: metot olarak
    await this.checkoutButton.click();
  }
}
```

- Locator'lar `readonly <ad> = this.page.getByTestId('...')` veya `this.page.locator('#id')` biçiminde **tek satırda** tanımlanır. Self-heal agent'ı ve statik koşucu bu biçimi okur.
- Locator önceliği: `getByTestId` → `#id` → rol/metin (`getByRole`). XPath ve sıra numarası (`nth(3)`) kullanılmaz.
- Page object assertion yapmaz; `verifyX()` metodu yazılmaz. Assertion testte durur.
- Metot adları eylemi anlatır: `applyCoupon`, `proceedToCheckout`. `clickButton2` gibi adlar kullanılmaz.

## Test kuralları

- `test` ve `expect` her zaman `../fixtures`'dan import edilir. Page object `new` ile oluşturulmaz; fixture olarak alınır.
- Her dosya tek bir `test.describe` bloğudur ve `{ tag: '@regression' }` taşır. Kritik yol testleri ayrıca `{ tag: '@smoke' }` alır.
- **Her test tek başına çalışır.** Testler paralel ve karışık sırada koşar (`fullyParallel`); bir test başka bir testin bıraktığı veriye, sıraya ya da ortak hesaba güvenmez. Kontrol: `npm run test:<hedef>:isolation` (her test 2 kez, 4 worker).
- Giriş gerektiren test kendi hesabını getirir (`signedInCustomer`, `newCustomer`). Ortak demo hesaplar sadece giriş testlerinde kullanılır. `shared_session: true` olan hedeflerde (yerel shopdemo) testler `setup/auth.setup.ts`'in kaydettiği oturumla başlar; giriş testleri `test.use(anonymous)` ile oturumsuz başlar.
- Beklenen değerler test verisinden **hesaplanır**; ekrandan kopyalanmaz.
- Kullanıcı, şifre, ürün adı, mesaj gibi değerler teste yazılmaz; `data/` modüllerinden gelir. Hesap ve şifreler `data/` içinde de yazılmaz: `.env`'den `requireEnv('...')` ile okunur, yeni değişken `.env.example`'a eklenir.
- Bir test tek bir davranışı doğrular. **Test edilen akış arayüzden, hazırlık API'den yapılır.** Testin ihtiyaç duyduğu hesap, sepet, favori gibi veriler `test-support/<hedef>/api/` üzerinden hazırlanır (ör. `newCustomer` fixture'ı); doğrulanan davranış ise her zaman ekrandan yürütülür. Giriş modülünde e-posta ve şifre daima forma yazılır; API'den gelen tek şey testin kendine ait hesabıdır. API'si olmayan, kontrol ettiğiniz uygulamada durum doğrudan hazırlanabilir (`seedCart`); üçüncü taraf sitenin iç veri formatına bağımlı olmayın.
- Hazırlık adımı başarısız olursa hata "Test data setup failed" ile başlar ve test verisi/ortam sorunu sayılır; ürün hatası açılmaz.
- `waitForTimeout`, `test.only`, `page.pause()` yasaktır. Playwright'ın otomatik beklemesine güvenin.
- Bir şey kanıtlamayan ya da açık bırakan kalıplar da yasaktır: `TODO`/placeholder, sadece `body` görünür kontrolü, `as any`, XPath, parola/token/cookie loglama. Kontrol kapısı bunları içeren üretilmiş testi reddeder.
- Sayfadaki JS hataları, `console.error` ve 5xx yanıtlar testi düşürmez; `test-base.ts` bunları "bulgu" olarak rapora ekler. Bir bulgu gerçek bir sorunsa ayrıca bug açılır ya da onu doğrulayan bir test yazılır.
- Test adları İngilizce ve davranışı anlatan cümlelerdir: "an error message appears for a wrong password". Kod, yorum ve log da İngilizcedir; uygulamanın ekranda gösterdiği metin (Türkçe olabilir) `data/messages.ts`'ten gelir.

## Uçtan uca (E2E) testler

- Bir müşterinin baştan sona yolculuğudur: kayıt, giriş, ürün bulma, sepet, ödeme, fatura. `@e2e` etiketi taşır; `npm run test:toolshop:e2e` ile çalışır.
- Hazırlıkta API kısayolu yoktur: hesap, sepet ve sipariş ekrandan yapılır. API sadece en sonda, ekranda görülenin gerçekten kaydedildiğini doğrulamak için kullanılır (`api.invoicesOf`).
- Az ve değerli tutulur: her biri farklı bir yolculuktur. Tek bir kuralı denemek modül testinin (veya API testinin) işidir.
- Yolculukların ortak adımları `ui-tests/<hedef>/support/journeys.ts`'tedir.

## Import kuralı

- `test-support` altındaki her şey alias ile alınır: `import { rules } from '@test-support/toolshop/data/rules'`. Uzun `../../../` yolları yazılmaz.
- Aynı klasör ağacındaki dosyalar göreli import'la alınır (`../fixtures`, `../pages/login.page`).
- `test-support` hiçbir zaman `ui-tests` veya `api-tests`'ten import yapmaz; bağımlılık tek yönlüdür.

## API testleri

- API testi uç noktanın kendisini doğrular: durum kodu, gövdedeki alanlar, hata mesajı, yetki. Arayüzün yaptığını tekrar etmez.
- `test`, `expect`, `endpoints` `../fixtures`'tan gelir. `api` ham istemcidir (her yanıtı test kontrol eder), `setup` sadece hazırlıktır (hata verirse "Test data setup failed").
- Değerler `test-support/<hedef>/data` ve `api-messages.ts`'ten gelir; bir kural iki katmanda aynı kaynaktan kontrol edilir.
- Hesap gerektiren test kendi e2e müşterisini (`customer` fixture'ı) kullanır; demo hesaplarla API testi yapılmaz.
- Bilinen hatalar UI'daki gibi `test.fail(true, knownBugs.x)` ile işaretlenir.
- Her API testinin bir senaryosu vardır (`API-Sxx`); `npm run scenarios:check` bunu kontrol eder.

## Test senaryoları

- Her otomatik test için `test-design/<hedef>/scenarios/` altında bir senaryo vardır; senaryonun `title`'ı testin adıyla birebir aynıdır. Yeni test = yeni senaryo, test adı değişirse senaryo da değişir.
- ID biçimi: `<PROJE>-S<NN>-<kısa-ad>` (ör. `TOOL-S04-search`). Numara bir kez verilir, yeniden kullanılmaz.
- Adımlar iş dilinde yazılır; `via` alanına locator değil page object üyesi/metodu yazılır. Self-heal locator'ı değiştirir, senaryo değişmez.
- Her adımın kendi beklenen sonucu vardır; beklenen değerler test verisinden gelir (ör. "3 x $11.48 = $34.44").
- Gerçek veri oluşturan senaryo `cleanup`'ta ne bıraktığını yazar; salt okunur senaryoda `cleanup` `null`'dır.
- `.json`'u değiştirip `npm run scenarios` çalıştırın; `.md`'yi elle düzenlemeyin.

## Yeni sayfa / component eklerken

1. Sınıfı yazın (`pages/` veya `components/`).
2. Sayfaysa `fixtures/index.ts`'e fixture ekleyin.
3. `config/pages/<hedef>.json` kaydına ekleyin (`pages` veya `components`).
4. Agent'ların da kullanabilmesi için `ui-tests/<hedef>/CONTEXT.md`'yi güncelleyin.
5. `npm run test:framework` ve `npm run check` çalıştırın.

## Agent değişiklikleri

- Agent'lar sadece `output/workspace/` kopyasında ve izinli klasörlerde çalışır (`config/settings.json` → `allowed_write_paths`).
- Hiçbir agent değişikliği otomatik olarak repoya girmez. `--promote` ile aktarılan dosyalar `git diff` ile incelenip normal bir değişiklik gibi gözden geçirilir.
- Prompt değişikliği yapan, önce ve sonra `npm run evals` çalıştırır; "REGRESSION vs the previous run: none" görmeden değişikliği almaz.
- Hata önce kuralla sınıflanır (`qa_agents/core/failure_rules.py`: ortam → test verisi → locator → uygulama). Ortam ve veri sorunlarında agent'a gidilmez; self-heal ve bug açılmaz. Yeni bir ortam/veri sinyali görürseniz (ör. yeni bir ağ hatası metni) kalıbı oraya ve `qa_agents/tests/test_failure_rules.py`'ye ekleyin.
- Agent'ın kararı kuralı aşamaz: kural "locator" demediyse self-heal açılmaz; `pipeline.triage_min_confidence` altındaki karar insana bırakılır.

## Göndermeden önce

```bash
npm run test:framework          # framework birim testleri
npm run scenarios:check         # her testin senaryosu var ve .md'ler güncel
npm run check                   # typecheck + lint + format kontrolü
npm run test:toolshop:smoke     # en azından kritik yol
```
