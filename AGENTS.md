# راهنمای ایجنت‌ها — مسائل Quera

این پوشه (`quera_problemsets`) ریشهٔ همهٔ حل‌های مسائل Quera است. دستورالعمل‌های ساختار، استخراج صورت مسئله، قالب‌ها و تست‌ها در اسکریپت‌های `scripts/` پیاده‌سازی شده‌اند؛ ایجنت فقط اسکریپت‌ها را اجرا می‌کند و لازم نیست جزئیات کدشان را بخواند (مگر برای تغییر یا توسعه).

## ساختار پوشه‌ها

- هر مسئله: `p<شماره>/` (شماره از انتهای URL؛ مثلاً `https://quera.org/problemset/3537/` ← `p3537/`)
- `p<شماره>/README.md` ← صورت مسئله عیناً از Quera (نمونهٔ مرجع: `p3537/README.md`)
- `p<شماره>/tests/<N>.in` و `<N>.out` ← تست‌ها (شمارهٔ نمونه در README همان شمارهٔ تست است؛ نمونهٔ بدون شماره `1` می‌شود)
- `p<شماره>/<زبان>/main.<ext>` ← کد حل (ابتدا از قالب خالی `code_templates/` کپی می‌شود)
- `scripts/create_problem.py` ← ساخت ساختار مسئله؛ `scripts/test.py` ← اجرای تست‌ها

## وقتی کاربر لینک مسئله را می‌فرستد

بدون پرسش بیشتر اجرا کن:

```bash
python scripts/create_problem.py "https://quera.org/problemset/<شماره>/"
```

- زبان پیش‌فرض C++ است. زبان دیگر: `--lang py` (یا `c`، `cxx`، `ts`، `go`، `rs`، `js`، `java`؛ چندتایی: `--lang py,cxx`).
- `--no-code` برای باز نکردن VS Code؛ `--html <path>` برای استفاده از HTML ذخیره‌شده به‌جای دانلود.
- اسکریپت به‌ترتیب مراحل زیر را اجرا می‌کند؛ هر مرحله یک ماژول جدا در `scripts/steps/` است:
  1. `parse_url.py` — استخراج شمارهٔ مسئله از لینک
  2. `fetch_page.py` — دانلود صفحهٔ مسئله با curl
  3. `extract_readme.py` — تبدیل HTML به قالب README
  4. `create_dirs.py` — ساخت `p<شماره>/` و `tests/`
  5. `write_readme.py` — نوشتن `README.md`
  6. `copy_template.py` — کپی قالب خالی زبان در `p<شماره>/<زبان>/`
  7. `parse_examples.py` — استخراج نمونه‌ها از README
  8. `write_tests.py` — نوشتن فایل‌های تست
  9. `open_vscode.py` — باز کردن VS Code روی پوشهٔ مسئله

هیچ فایل یا پوشهٔ موجودی بازنویسی نمی‌شود؛ فقط قسمت‌های ناموجود اضافه می‌شوند. خروجی و کامنت‌های اسکریپت‌ها انگلیسی است.

**پیاده‌سازی راه‌حل ممنوع است مگر کاربر صریحاً بخواهد** («حلش کن»، «راه‌حل بده»، «پیاده‌سازی کن»). تا آن زمان فایل کد فقط همان اسکلت قالب است.

## پیاده‌سازی راه‌حل

- فقط با درخواست صریح کاربر.
- کد را در همان فایل قالب‌کپی‌شده بنویس و ساختار پوشه‌ها را تغییر نده.
- بعد از پیاده‌سازی تست‌ها را اجرا کن و تا پاس شدن همه ادامه بده: `python scripts/test.py p<شماره>`
- کد را در پاسخ خلاصه نکن؛ مسیر فایل و نتیجهٔ تست‌ها را بگو.

## اجرای تست‌ها

```bash
python scripts/test.py p<شماره>
```

گزینه‌ها: `--lang cxx`، `--timeout 5`، `--strict`، `--verbose`. کد خروج: ۰ = همه پاس، ۱ = تست ناموفق، ۲ = خطای راه‌اندازی.

## نکات

- متن صورت مسئله و نمونه‌ها عیناً از Quera کپی می‌شوند؛ نه بازنویسی، نه خلاصه‌سازی.
- افزودن چند تست لبه (حداقل/حداکثر مقادیر مجاز و ...) با محاسبهٔ دقیق خروجی تشویق می‌شود.
- قالب‌های خالی در `code_templates/` و راهنمایشان در `code_templates/README.md` است.
- برای زبان جدید: `scripts/steps/copy_template.py` و `scripts/test.py` را به‌روز کن.
- جزئیات قواعد README و استخراج در `scripts/steps/extract_readme.py` است.

## گیت

این پوشه یک مخزن گیت است و هدفش دنبال‌کردن تغییرات **خود کدهای حل مسئله** (`p<شماره>/<زبان>/main.<ext>`) و تست‌ها (`p<شماره>/tests/`) است.

- فایل‌های باینری کامپایل‌شده (`*.exe`، `*.o` و ...) و خروجی graphify (`graphify-out/`) در `.gitignore` هستند و هرگز کامیت نمی‌شوند.
- **بعد از هر تغییر معنادار** (پیاده‌سازی/اصلاح راه‌حل، افزودن یا اصلاح تست، افزودن مسئلهٔ جدید، تغییر اسکریپت‌ها یا `AGENTS.md`) تغییرات را کامیت کن؛ لازم نیست برای هر ویرایش جزئی در میانهٔ کار کامیت بزنی — یک کامیت وقتی تست‌ها پاس شدند کافی است.
- قبل از کامیت تست‌های مسئلهٔ مربوطه را اجرا کن: `python scripts/test.py p<شماره>`. اگر تستی ناموفق است کامیت نکن (مگر این‌که کاربر بخواهد وضعیت ناتمام ثبت شود و صریحاً بگوید).
- پیام کامیت کوتاه و انگلیسی، با پیشوند شمارهٔ مسئله، مثلاً:
  - `p3429: implement solution`
  - `p3429: fix edge case for empty input`
  - `p3429: add edge-case tests`
  - `p3537: add problem scaffold`
  - `scripts: update test runner`
- فقط فایل‌های مربوط به همان تغییر را stage و کامیت کن (`git add <paths>`)، نه `git add -A` کورکورانه؛ تغییرات نیمه‌کارهٔ سایر مسائل را وارد کامیت نکن.
- هرگز `--force`، `reset --hard`، `rebase` روی تاریخچهٔ مشترک یا push بدون درخواست صریح کاربر انجام نده.
- قبل از شروع کار روی مسئلهٔ جدید یا ادامهٔ کار، `git status` و `git log --oneline -5` را برای دیدن تغییرات کامیت‌نشده ببین؛ اگر تغییرات ناخواسته‌ای هست که خودت ایجاد نکرده‌ای، دست نزن و به کاربر بگو.
- خط پایان پیام کامیت (وقتی ایجنت در Claude Code کامیت می‌کند): `Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>`

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- When graphify-out/graph.json exists, use the graph before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. For a precise structural lookup, run a terse `file:line` command — `graphify def NAME`, `graphify callers NAME` / `graphify callees NAME` (add `--depth 3` for callers of callers), `graphify chain FROM TO`, `graphify importers FILE`, `graphify tests NAME`, or `graphify outline FILE`; `callers` already cross-checks with rg, so do not grep again to confirm. Use `graphify query "<question>"` for a broad question about how a feature spans files. Read raw files only for the lines these commands point to. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

# graphify
- **graphify** (`.claude/skills/graphify/SKILL.md`) - any input to knowledge graph. Trigger: `/graphify`
When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.
