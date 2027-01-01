# راهنمای ایجنت‌ها — مسائل Quera

این پوشه (`quera_problemsets`) ریشهٔ همهٔ حل‌های مسائل Quera است. دستورالعمل‌های ساختار، استخراج صورت مسئله، قالب‌ها و تست‌ها در اسکریپت‌های `scripts/` پیاده‌سازی شده‌اند؛ ایجنت فقط اسکریپت‌ها را اجرا می‌کند و لازم نیست جزئیات کدشان را بخواند (مگر برای تغییر یا توسعه).

## 🔴 قانون طلایی: محدودیت در اسکریپت، نه دستور به ایجنت

> **هر رفتاری که باید تضمین شود باید در خود اسکریپت‌ها اعمال شود (حذف گزینه، اعتبارسنجی، خطای سخت، پیش‌فرض اجباری) — نه با دستور «انجام بده / انجام نده» در این فایل. اگر مشکلی از رفتار ایجنت پیش آمد، اولویت اول اصلاح اسکریپت است تا آن رفتار اصلاً ممکن نباشد؛ اضافه‌کردن یک جملهٔ نصیحت‌آمیز به AGENTS.md آخرین گزینه و فقط برای کارهایی است که اسکریپت نمی‌تواند اعمال کند.**
>
> مثال: مشکل «باز نشدن خودکار VS Code» نه با جملهٔ «`--no-code` نده» حل شد، بلکه با حذف کامل گزینهٔ `--no-code` از `create_problem.py` و خطا کردن اسکریپت در صورت شکست باز شدن VS Code.

## ساختار پوشه‌ها

- هر مسئله: `p<شماره>/` (شماره از انتهای URL؛ مثلاً `https://quera.org/problemset/3537/` ← `p3537/`)
- `p<شماره>/README.md` ← صورت مسئله عیناً از Quera (نمونهٔ مرجع: `p3537/README.md`)
- `p<شماره>/tests/<N>.in` و `<N>.out` ← تست‌ها (شمارهٔ نمونه در README همان شمارهٔ تست است؛ نمونهٔ بدون شماره `1` می‌شود)
- `p<شماره>/<زبان>/main.<ext>` ← کد حل (ابتدا از قالب خالی `code_templates/` کپی می‌شود)
- `scripts/problem_setup/create_problem.py` ← ساخت ساختار مسئله؛ `scripts/problem_testing/run_problem_tests.py` ← اجرای تست‌ها

## وقتی کاربر لینک مسئله را می‌فرستد

بدون پرسش بیشتر اجرا کن:

```bash
python scripts/problem_setup/create_problem.py "https://quera.org/problemset/<شماره>/"
```

- زبان پیش‌فرض C++ است. زبان دیگر: `--lang py` (یا `c`، `cxx`، `ts`، `go`، `rs`، `js`، `java`؛ چندتایی: `--lang py,cxx`).
- `--html <path>` برای استفاده از HTML ذخیره‌شده به‌جای دانلود.
- گزینه‌ای برای باز نکردن VS Code وجود ندارد؛ مرحلهٔ باز کردن VS Code همیشه اجرا می‌شود و اگر شکست بخورد اسکریپت با کد خروج ۱ و پیام خطا تمام می‌شود.
- اسکریپت به‌ترتیب مراحل زیر را اجرا می‌کند؛ هر مرحله یک ماژول جدا در `scripts/problem_setup/steps/` است:
  1. `parse_url.py` — استخراج شمارهٔ مسئله از لینک
  2. `fetch_page.py` — دانلود صفحهٔ مسئله با curl
  3. `extract_readme.py` — تبدیل HTML به قالب README
  4. `create_dirs.py` — ساخت `p<شماره>/` و `tests/`
  5. `write_readme.py` — نوشتن `README.md`
  6. `copy_template.py` — کپی قالب خالی زبان در `p<شماره>/<زبان>/`
  7. `parse_examples.py` — استخراج نمونه‌ها از README
  8. `write_tests.py` — نوشتن فایل‌های تست
  9. `open_vscode.py` — باز کردن VS Code روی پوشهٔ مسئله (اجباری؛ شکست = خطا)

هیچ فایل یا پوشهٔ موجودی بازنویسی نمی‌شود؛ فقط قسمت‌های ناموجود اضافه می‌شوند. خروجی و کامنت‌های اسکریپت‌ها انگلیسی است.

**پیاده‌سازی راه‌حل ممنوع است مگر کاربر صریحاً بخواهد** («حلش کن»، «راه‌حل بده»، «پیاده‌سازی کن»). تا آن زمان فایل کد فقط همان اسکلت قالب است.

## پیاده‌سازی راه‌حل

- فقط با درخواست صریح کاربر.
- کد را در همان فایل قالب‌کپی‌شده بنویس و ساختار پوشه‌ها را تغییر نده.
- بعد از پیاده‌سازی تست‌ها را اجرا کن و تا پاس شدن همه ادامه بده: `python scripts/problem_testing/run_problem_tests.py p<شماره>`
- کد را در پاسخ خلاصه نکن؛ مسیر فایل و نتیجهٔ تست‌ها را بگو.

## اجرای تست‌ها

```bash
python scripts/problem_testing/run_problem_tests.py p<شماره>
```

گزینه‌ها: `--lang cxx`، `--timeout 5`، `--strict`، `--verbose`. کد خروج: ۰ = همه پاس، ۱ = تست ناموفق، ۲ = خطای راه‌اندازی.

## نکات

- متن صورت مسئله و نمونه‌ها عیناً از Quera کپی می‌شوند؛ نه بازنویسی، نه خلاصه‌سازی.
- افزودن چند تست لبه (حداقل/حداکثر مقادیر مجاز و ...) با محاسبهٔ دقیق خروجی تشویق می‌شود.
- قالب‌های خالی در `code_templates/` و راهنمایشان در `code_templates/README.md` است.
- برای زبان جدید: `scripts/problem_setup/steps/copy_template.py` و `scripts/problem_testing/run_problem_tests.py` را به‌روز کن.
- جزئیات قواعد README و استخراج در `scripts/problem_setup/steps/extract_readme.py` است.

## گیت

این پوشه یک مخزن گیت است و هدفش دنبال‌کردن تغییرات **خود کدهای حل مسئله** (`p<شماره>/<زبان>/main.<ext>`) و تست‌ها (`p<شماره>/tests/`) است. **کامیت را دستی با `git` انجام نده؛ همیشه از اسکریپت‌های زیر استفاده کن** (خروجی و خطاها انگلیسی است).

| کار | دستور |
|---|---|
| دیدن وضعیت مخزن (تغییرها به‌تفکیک مسئله) | `python scripts/repo_management/show_repo_status.py` |
| ثبت تغییرات (تست + stage + کامیت) | `python scripts/repo_management/commit_changes.py -m "p<شماره>: <توضیح>"` |
| ثبت با توضیح دلخواه (بدنهٔ کامیت) | `python scripts/repo_management/commit_changes.py -m "p<شماره>: ..." -d "Short English description."` |
| تازه‌سازی خودکار پیام کامیت | `python scripts/repo_management/commit_changes.py` |
| فقط یک مسئله | `python scripts/repo_management/commit_changes.py --problem p3429 -m "p3429: ..."` |
| دیدن برنامه بدون ثبت | `python scripts/repo_management/commit_changes.py --dry-run` |
| تاریخچه | `python scripts/repo_management/show_commit_history.py` یا `python scripts/repo_management/show_commit_history.py p3429` |
| برگرداندن آخرین کامیت (تغییرها می‌مانند) | `python scripts/repo_management/undo_last_commit.py` |
| اعمال روی گیت‌هاب | `python scripts/repo_management/commit_changes.py --push` |

رفتار `save.py`:
- تغییرها را با `--problem` محدود می‌کند؛ بدون آن همهٔ تغییرها (شامل فایل‌های اسکریپت) انتخاب می‌شوند.
- برای مسئله‌هایی که کد حل (`main.*`) یا تست‌هایشان تغییر کرده، `scripts/problem_testing/run_problem_tests.py` را اجرا می‌کند؛ **اگر تستی شکست بخورد کامیت نمی‌کند** (خروج ۱). `--no-test` برای رد کردن؛ تغییر فقط در README نیازی به تست ندارد، و مسئلهٔ بدون کد حل (اسکلت) هم کامیت می‌شود.
- فقط فایل‌های انتخاب‌شده را stage می‌کند، عبارت `Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>` را به پیام اضافه می‌کند (مگر `--no-trailer`)، و در `--push` روی remote می‌فرستد (اگر remote نباشد، بدون خطا رد می‌شود).
- هر کامیت علاوه بر عنوان، یک **توضیح کوتاه انگلیسی** (بدنه) هم دارد: از `-d "..."`، یا خط‌های بعدی `-m`، یا اگر داده نشود به‌صورت خودکار از روی تغییرها ساخته می‌شود (مثل `- p3429: update (cxx/main.cpp; 2 test(s))` یا `- scripts: update save.py`).
- `undo.py` هرگز محتوای فایل‌ها را پاک نمی‌کند و اگر کامیت به upstream push شده باشد از undo امتناع می‌کند.
- `git push` را فقط با `--push` (درخواست صریح کاربر) انجام بده؛ هرگز `--force`، `reset --hard` یا `rebase` روی تاریخچهٔ مشترک.

قواعد پیام کامیت (کوتاه، انگلیسی، با پیشوند؛ عنوان + توضیح کوتاه انگلیسی):
- `p3429: implement solution`
- `p3429: fix edge case for empty input`
- `p3429: add edge-case tests`
- `p3537: add problem` (هنگام ساخت اسکلت با `create_problem.py`)
- `scripts: update test runner`
- توضیح (بدنه) همیشه انگلیسی و مختصر است؛ اگر `-d` نداده‌ای، `save.py` خودش از روی فایل‌های تغییرکرده می‌سازد.

بعد از تمام‌شدن هر تغییر معنادار (پیاده‌سازی/اصلاح راه‌حل، افزودن یا اصلاح تست، افزودن مسئله، تغییر اسکریپت‌ها/`AGENTS.md`) یک بار `save.py` را اجرا کن؛ تغییرات نیمه‌کارهٔ سایر مسائل را با `--problem` مستثنا کن. فایل‌های باینری (`*.exe`) و `graphify-out/` در `.gitignore` هستند.

قبل از شروع کار روی مسئلهٔ جدید: `repo_status.py` و `history.py -n 5` را ببین؛ اگر تغییر ناخواسته‌ای هست که خودت ایجاد نکرده‌ای، دست نزن و به کاربر بگو.

تست‌های خود اسکریپت‌ها: `python scripts/repo_management/tests/test_repo_management.py`.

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
