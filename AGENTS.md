# راهنمای ایجنت‌ها — مسائل Quera

این پوشه (`quera_problemsets`) ریشهٔ همهٔ حل‌های مسائل Quera است. دستورالعمل‌ها به مهارت‌های اتمیک در `.claude/skills/` منتقل شده‌اند؛ این فایل فقط فهرست و قاعدهٔ کلی است. دستورالعمل‌های ساختار، استخراج صورت مسئله، قالب‌ها و تست‌ها در اسکریپت‌های `scripts/` پیاده‌سازی شده‌اند؛ ایجنت فقط اسکریپت‌ها را اجرا می‌کند.

## 🔴 قانون طلایی: محدودیت در اسکریپت، نه دستور به ایجنت

هر رفتاری که باید تضمین شود باید در خود اسکریپت‌ها اعمال شود (حذف گزینه، اعتبارسنجی، خطای سخت، پیش‌فرض اجباری) — نه با دستور «انجام بده / انجام نده». اگر مشکلی از رفتار ایجنت پیش آمد، اولویت اول اصلاح اسکریپت است تا آن رفتار اصلاً ممکن نباشد؛ اضافه‌کردن یک جملهٔ نصیحت‌آمیز آخرین گزینه و فقط برای کارهایی است که اسکریپت نمی‌تواند اعمال کند.

## ورک‌فلو نهایی

از لینک (یا انتخاب مسئله) تا کامیت/PR روی گیت‌هاب: مهارت `quera-workflow` — شامل انتخاب مسئله (`quera-pick-problem`)، ساخت اسکلت (`quera-create-problem`)، حل (`quera-implement-solution`)، تست (`quera-run-tests`)، آپلود در کوئرا (`quera-upload-submission` + `quera-confirm-acceptance`) و گیت (`git-*`).

## مهارت‌ها (`.claude/skills/`)

**ساخت اسکلت مسئله:** `quera-parse-url`، `quera-fetch-page`، `quera-extract-readme`، `quera-create-dirs`، `quera-write-readme`، `quera-copy-template`، `quera-parse-examples`، `quera-write-tests`، `quera-open-vscode`، `quera-create-problem`

**انتخاب مسئله و حل:** `quera-pick-problem`، `quera-implement-solution`، `quera-run-tests`، `quera-add-edge-tests`

**آپلود در کوئرا:** `quera-upload-submission` (`scripts/problem_upload/upload_submission.py`)، `quera-confirm-acceptance`

**گیت:** `git-start-change-branch`، `git-commit-changes`، `git-finish-branch`، `git-sync-after-merge`، `git-status-and-history`، `git-undo-last-commit`، `git-branch-rules`، `git-commit-message-rules`، `git-forbidden-ops`

**قواعد مسئله:** `quera-problem-layout`، `quera-readme-rules`، `quera-solution-policy`، `quera-edge-tests`، `quera-template-langs`، `quera-test-runner`

**ابزارها:** `graphify-usage`، `scripts-tests-runner`

## آپلود در کوئرا (نیاز به ورود کاربر)

```bash
python scripts/problem_upload/upload_submission.py p<شماره> --lang cxx
```

اسکریپت مرورگر را باز می‌کند؛ اگر وارد نشده باشید منتظر می‌ماند تا **خود کاربر** در پنجرهٔ مرورگر وارد شود (اسکریپت هرگز نام‌کاربری/رمز نمی‌پرسد یا ذخیره نمی‌کند). سپس فایل را آپلود می‌کند و تا نتیجهٔ داوری صبر می‌کند. کد خروج: ۰ پذیرفته (۱۰۰)، ۱ رد، ۲ خطا/تایم‌اوت. پیش‌نیاز: `python -m pip install playwright` (از Chrome/Edge نصب‌شده استفاده می‌کند).

## تست‌های خود اسکریپت‌ها

```bash
python scripts/repo_management/tests/test_repo_management.py
python scripts/problem_upload/tests/test_upload_submission.py
```

## graphify

When the user types `/graphify`, use the installed graphify skill (`.claude/skills/graphify/SKILL.md`) first. Rules are in `.claude/skills/graphify-usage/SKILL.md`.
