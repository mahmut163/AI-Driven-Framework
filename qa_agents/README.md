# qa_agents — yapay zekâ tarafı

Projenin Python tarafının tamamı: test üreten, koşan, hatayı sınıflayan, kırılan locator'ı onaran ve rapor yazan agent'lar ve bu agent'ların ölçümü. Sadece Python standart kütüphanesini kullanır; ek paket kurulmaz.

```
qa_agents/
├── agents/          Dört agent. Her birinde: agent.py (mantık), prompt_v1.md (modele giden talimat),
│   │                mock.py (gerçek model olmadan çalışan, bilerek kusurlu sürüm)
│   ├── generator/   user story → Playwright testi; templates/ hedef başına test şablonları
│   ├── triage/      başarısız testi sınıflar: locator_changed / product_bug / flaky / ...
│   ├── healer/      kırılan locator için page object'te tek satırlık düzeltme önerir
│   └── reporter/    koşu sonucunu özetler (rakamlar gerçek sonuçla kontrol edilir)
├── orchestrator/    pipeline: üret → koş → sınıfla → onar → raporla; onay politikası, rapor, komut satırı
├── llm/             Claude istemcisi; config/settings.json → llm.mode: "mock" ya da "anthropic"
├── evals/           agent ölçümü: datasets/ (altın setler), graders (puanlayıcılar), judge (LLM hakem),
│                    rubrics/ (hakem kriterleri), runner (k deneme, eşik, regresyon kontrolü)
├── core/            herkesin kullandığı temel: modeller, hata sınıflandırma kuralları (failure_rules),
│                    kalite kapıları (quality_gates), locator/DOM analizi, ayarlar, .env yükleyici, maskeleme
├── tools/           agent'ların araçları: koşucular (Playwright / statik), bug kaydı, workspace
│                    (agent'ların çalışma kopyası), kanıt paketi, test geçmişi, sayfa kaydı
├── cli/             yardımcı komutlar: precheck (site hazır mı), metrics (flaky/trend), scenarios
│                    (manuel senaryoları üret/kontrol et), migrate (eski düzeni taşı), build_eval_datasets
└── tests/           bu paketin birim testleri
```

## Komutlar

| Komut | Ne yapar |
|---|---|
| `npm run agents` | Pipeline'ı yerel demoda çalıştırır (`-- --target toolshop --headed` gibi seçenekler eklenebilir) |
| `npm run evals` | Agent'ları altın setlere karşı ölçer; sonuç `output/eval-results/` |
| `npm run test:framework` | Bu paketin birim testleri |
| `npm run precheck -- --target toolshop` | Site teste hazır mı? (0: hazır, 1: koşma) |
| `npm run metrics -- --target toolshop` | Son koşulardan flaky testler, başarı trendi, en yavaş testler |
| `npm run scenarios` / `npm run scenarios:check` | Manuel senaryoların `.md` ikizlerini üretir / senkron mu kontrol eder |
| `npm run migrate` | Eski klasör düzenini bu yapıya taşır (`-- --apply` ile uygular) |

## Bağımlılık yönü

`core` hiçbir şeye bağlı değildir; `tools` ve `llm` sadece `core`'a; `agents` bunlara; `orchestrator` ve `evals` en üstte hepsine. Yeni kod bu yönü bozmaz: `core` içinden bir agent'ı import etmek yasaktır.
