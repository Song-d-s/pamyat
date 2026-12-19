# Память

> **ابحث في سنوات من محادثات واتساب وتيليجرام بلغة طبيعية — دون أن تترك بياناتك جهازك.**

**Память** (بالروسية: «ذاكرة») أداة سطر أوامر محلية بالكامل. تستورد ملفات المحادثات المصدّرة من واتساب وتيليجرام، تبني فهرساً هجيناً (كلمات مفتاحية + دلالي) داخل ملف SQLite واحد، وتجيب على أسئلتك بلغة طبيعية. لا حساب، لا API، لا مفاتيح، ولا اتصال خارج جهازك.

```bash
pip install pamyat
pamyat demo
```

`pamyat demo` يبني قاعدة تجريبية في ثوانٍ ويجيب على أول سؤال — دون أي إعداد.

---

## المشكلة

- البحث الحرفي يضيع بين آلاف الرسائل: تكتب كلمة واحدة، فلا تجد ما تبحث عنه.
- الأسئلة الطبيعية مثل «متى اتفقنا على موعد السفر؟» أو «ماذا وعد أحمد بخصوص المشروع؟» لا يجيب عنها البحث التقليدي.
- معظم الأدوات ترفع محادثاتك إلى السحابة.
- الأدوات القائمة إما لنظام واحد (macOS) أو لا تجمع واتساب وتيليجرام مع دعم عربي جيد.

**Память** تحل هذا كله في أداة واحدة خفيفة: ملف التصدير + SQLite + بحث هجين + تلخيص محلي.

## الميزات

| الميزة | الوصف |
|---|---|
| استيراد مرن | واتساب `.txt` (أندرويد وiOS، عربي/إنجليزي، رسائل متعددة الأسطر) وتيليجرام `.json` |
| بحث هجين | FTS5 (BM25) + متجهات (`sqlite-vec` أو بديل محمول) + دمج RRF |
| بحث بلغة طبيعية | «موعد السفر» أو «وعود أحمد» مع السياق والتاريخ والمرسل |
| تلخيص عربي | عبر Ollama المحلي مع نموذج `granite3.2:8b` |
| استخراج الالتزامات | «من وعد بماذا ومتى» كمصفوفة JSON منظمة |
| محلي 100% | لا شبكة إلا `localhost` لـ Ollama، وفحص ذلك في `pamyat doctor` |
| فهرس احتياطي | يعمل كاملاً دون تنزيل نماذج: مطابقة كلمات وn-grams مع قاعدة واحدة |
| JSON | `--json` لكل الأوامر المناسبة للتكامل والأتمتة |

## البدء السريع

### 1. التثبيت

```bash
# النواة (خفيفة)
pip install pamyat

# بحث دلالي حقيقي + sqlite-vec
pip install "pamyat[semantic]"
```

يتطلب Python 3.11 أو أحدث. النواة تعتمد على `typer` و`rich` و`httpx` فقط.

### 2. جرّب في 30 ثانية

```bash
pamyat demo
```

يستورد محادثتي واتساب وتيليجرام تجريبيتين، يبني الفهرس، ويطبع أفضل النتائج لسؤال «موعد السفر».

### 3. استورد محادثاتك

**واتساب:** من التطبيق: المحادثة → قائمة → «المزيد» → «تصدير المحادثة» → «بدون وسائط». ستحصل على ملف `.txt`.

**تيليجرام (Telegram Desktop):** الإعدادات → الخصوصية والأمان → «تصدير بياناتي» → اختر «المحادثات» → JSON. ستحصل على `result.json`.

```bash
pamyat import chat.txt
pamyat import result.json --chat "فريق العمل"
pamyat import *.txt --platform whatsapp
```

الاستيراد آمن للتكرار: إعادة استيراد الملف نفسه لا تضيف رسائل مكررة.

### 4. ابنِ الفهرس الدلالي

```bash
pamyat embed
```

- مع `[semantic]`: يستخدم `fastembed` والنموذج `intfloat/multilingual-e5-small` (384 بعداً). يُنزَّل النموذج مرة واحدة ثم يعمل دون شبكة.
- بدونه: يستخدم الفهرس الاحتياطي `hash` (كلمات + حروف) فوراً.

### 5. اسأل

```bash
pamyat search "متى اتفقنا على موعد السفر؟"
pamyat search "وعود أحمد" --chat "العمل" --limit 5
pamyat search "خطة التسويق" --mode semantic
pamyat search "التقرير" --json
```

### 6. لخّص واستخرج الالتزامات (اختياري، عبر Ollama)

```bash
# ثبّت Ollama من https://ollama.com ثم:
ollama pull granite3.2:8b

pamyat summarize --chat "رحلة العمل"
pamyat summarize --last 100 --json
pamyat tasks --chat "فريق العمل"
```

مثال خرج `tasks`:

```json
[
  { "who": "أحمد", "what": "حجز تذاكر الطيران", "when": "اليوم" },
  { "who": "سارة", "what": "تجديد جوازات السفر", "when": "قبل يوم الثلاثاء" }
]
```

## الأوامر

| الأمر | الوظيفة |
|---|---|
| `pamyat demo` | تجربة فورية ببيانات مرفقة |
| `pamyat import PATH...` | استيراد ملفات واتساب/تيليجرام |
| `pamyat embed [--reset]` | بناء التضمينات أو إعادة بنائها |
| `pamyat search QUERY` | بحث هجين/حرفي/دلالي |
| `pamyat summarize` | تلخيص محادثة بالعربية |
| `pamyat tasks` | استخراج الالتزامات كـ JSON |
| `pamyat chats` | قائمة المحادثات وعدد الرسائل |
| `pamyat stats` | إحصاءات قاعدة البيانات |
| `pamyat doctor` | فحص الإعداد المحلي والمكوّنات الاختيارية |
| `pamyat --version` | عرض الإصدار |

خيارات عامة: `--db PATH` لاختيار ملف القاعدة (الافتراضي `~/.pamyat/pamyat.db`).

## الخصوصية

- التخزين محلي في ملف SQLite واحد: `~/.pamyat/pamyat.db`.
- لا يوجد أي كود يرسل بيانات إلى خادم خارجي.
- `PAMYAT_OLLAMA_URL` و`PAMYAT_EMBED_MODEL` وغيرها لا تسمح إلا بعناوين `localhost` / `127.0.0.1` / `::1`.
- `fastembed` قد ينزّل النموذج مرة واحدة من الإنترنت عند أول استخدام؛ بعدها يعمل محلياً. إن أردت منع أي اتصال تماماً استخدم `PAMYAT_EMBED_BACKEND=hash`.
- `pamyat doctor` يعرض حالة Ollama وsqlite-vec والنموذج، ولا يتصل بأي عنوان غير محلي.
- ملفات `.db` مستثناة في `.gitignore`. لا تشارك قاعدة بياناتك.

تفاصيل أكثر في [docs/privacy.md](docs/privacy.md).

## لماذا ليس whatsapp-total-recall؟

| | Память | whatsapp-total-recall |
|---|---|---|
| النظام | Windows / macOS / Linux | macOS فقط |
| المصدر | ملف التصدير الرسمي | قراءة قاعدة البيانات مباشرة |
| المنصات | واتساب + تيليجرام | واتساب |
| البحث | هجين (كلمات + دلالي) | حرفي/دلالي محدود |
| التلخيص | محلي عبر Ollama | غير مذكور |
| العربية | تطبيع عربي للبحث | غير مُحسَّن |

## كيف يعمل

```
┌─────────────────────────────────────────┐
│           واجهات المستخدم               │
│  CLI (Typer) │ Tauri App │ MCP Server   │
└──────────────────┬──────────────────────┘
                   │
┌──────────────────▼──────────────────────┐
│             طبقة الخدمات                │
│ Importer │ Indexer │ Searcher │ Summ.   │
└──────────────────┬──────────────────────┘
                   │
┌──────────────────▼──────────────────────┐
│         SQLite واحد (pamyat.db)         │
│ messages │ FTS5 │ vec0 │ summaries     │
└─────────────────────────────────────────┘
```

1. **المستورد** يحوّل الملف إلى `Message(platform, chat_id, sender, timestamp, text)` ويحذف التكرار ببصمة SHA-256.
2. **فهرس FTS5** يخزّن نصاً مطبَّعاً (إزالة التشكيل وتوحيد الألف والياء والتاء المربوطة) ليجد «احمد» و«أحمد» و«موعدُ» و«موعد» جميعاً.
3. **الفهرس الدلالي** يخزّن متجهاً لكل رسالة في `sqlite-vec` (`vec0`) مع نسخة محمولة في `message_vectors`.
4. **البحث الهجين** يدمج ترتيب FTS5 وترتيب KNN عبر Reciprocal Rank Fusion: `Σ 1/(60 + rank)`.
5. **التلخيص** يرسل نص المحادثة إلى Ollama المحلي فقط.

تفاصيل في [docs/architecture.md](docs/architecture.md).

## المكدس التقني

| الطبقة | الاختيار |
|---|---|
| اللغة | Python 3.11+ |
| CLI | `typer` + `rich` |
| قاعدة البيانات | SQLite + FTS5 + `sqlite-vec` (اختياري) |
| التضمينات | `multilingual-e5-small` عبر `fastembed` (اختياري) + بديل `hash` مدمج |
| التلخيص | Ollama + `granite3.2:8b` |
| الواجهة لاحقاً | Tauri v2 + `tauri-plugin-sql` |

## الإعدادات

| المتغير | الافتراضي | المعنى |
|---|---|---|
| `PAMYAT_DB` | `~/.pamyat/pamyat.db` | مسار قاعدة البيانات |
| `PAMYAT_EMBED_BACKEND` | `auto` | `auto` أو `fastembed` أو `hash` |
| `PAMYAT_EMBED_MODEL` | `intfloat/multilingual-e5-small` | نموذج التضمين (بدائل: `intfloat/multilingual-e5-large` أو `BAAI/bge-m3`) |
| `PAMYAT_OLLAMA_URL` | `http://localhost:11434` | عنوان Ollama المحلي فقط |
| `PAMYAT_OLLAMA_MODEL` | `granite3.2:8b` | نموذج التلخيص (بديل أخف: `granite3.2:2b`) |

> إذا غيّرت النموذج أو الخلفية بعد بناء التضمينات، شغّل `pamyat embed --reset`. الأداة ترفض خلط متجهات من نماذج مختلفة وتخبرك بذلك.

## التطوير

```bash
git clone https://github.com/dide0x0/pamyat.git
cd pamyat
python -m venv .venv
source .venv/bin/activate   # على Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

اختبارات المشروع لا تحتاج إنترنت ولا Ollama ولا `sqlite-vec`؛ كلها تعمل بالبديل المدمج.

### هيكل المشروع

```
pamyat/
├── pyproject.toml
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── src/pamyat/
│   ├── cli.py              # أوامر Typer
│   ├── config.py           # الإعدادات والتحقق من localhost
│   ├── models.py           # Message
│   ├── storage.py          # SQLite + تحميل sqlite-vec
│   ├── textnorm.py         # تطبيع عربي مشترك
│   ├── data/               # محادثات تجريبية
│   ├── importers/
│   │   ├── base.py
│   │   ├── whatsapp.py
│   │   └── telegram.py
│   ├── index/
│   │   ├── schema.sql
│   │   ├── embedder.py
│   │   └── indexer.py
│   ├── search/
│   │   ├── fts.py
│   │   ├── vector.py
│   │   ├── hybrid.py
│   │   └── service.py
│   └── summarize/
│       └── ollama_client.py
├── tests/
└── docs/
```

## خارطة الطريق

- [x] مستورد واتساب وتيليجرام + FTS5 + بحث هجين + RRF
- [x] تلخيص عربي واستخراج التزامات عبر Ollama
- [x] أمر demo وdoctor واختبارات
- [ ] مستورد Discord وSignal
- [ ] خط زمني للموضوعات
- [ ] OCR عربي للقطات الشاشة (اختياري)
- [ ] واجهة سطح مكتب Tauri v2
- [ ] خادم MCP لاستخدام Память من وكلاء محليين

## المساهمة

نرحب بالمساهمات. اقرأ [CONTRIBUTING.md](CONTRIBUTING.md). هناك أفكار مناسبة كأول مساهمة، مثل إضافة مستورد Discord أو تحسين المطابقة العربية.

## الترخيص

MIT — راجع [LICENSE](LICENSE).
