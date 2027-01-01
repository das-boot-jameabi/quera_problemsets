# قالب‌های کد

این پوشه قالب خالی فایل پیاده‌سازی برای هر زبان است. هنگام ساخت ساختار یک مسئلهٔ جدید، فایل زبان موردنظر از اینجا **کپی** می‌شود؛ قالب‌ها را فقط زمانی ویرایش کن که بخواهی قالب همهٔ مسئله‌های آینده عوض شود.

| زبان | قالب | مقصد در پوشهٔ مسئله | ساخت | اجرا |
|------|------|---------------------|------|------|
| C++ | `cxx/main.cpp` | `p<شماره>/cxx/main.cpp` | `g++ -std=gnu++17 -O2 -o main main.cpp` | `./main` |
| C | `c/main.c` | `p<شماره>/c/main.c` | `gcc -std=gnu11 -O2 -o main main.c` | `./main` |
| Python | `py/main.py` | `p<شماره>/py/main.py` | — | `python main.py` |
| TypeScript | `ts/main.ts` | `p<شماره>/ts/main.ts` | — | `node main.ts` (Node 22.18+) یا `tsx main.ts` |
| Go | `go/main.go` | `p<شماره>/go/main.go` | `go build -o main main.go` | `./main` |
| Rust | `rs/main.rs` | `p<شماره>/rs/main.rs` | `rustc --edition 2021 -O main.rs -o main` | `./main` |
| JavaScript | `js/main.js` | `p<شماره>/js/main.js` | — | `node main.js` |

نکته‌ها:

- محتوای قالب‌ها فقط اسکلت برنامه است؛ پیاده‌سازی راه‌حل داخل آن انجام نمی‌شود مگر کاربر صریحاً بخواهد.
- اسکریپت `scripts/problem_testing/run_problem_tests.py` همهٔ زبان‌های جدول بالا را می‌شناسد و بدون نیاز به ساخت دستی، برنامه را در پوشهٔ موقت کامپایل و تست می‌کند.
- برای TypeScript، اسکریپت به ترتیب از `tsx`، سپس Node نسخهٔ ۲۲.۱۸+ (type stripping داخلی)، سپس `deno`، و در نهایت `tsc` + `node` استفاده می‌کند؛ فقط کدهای «قابل پاک‌شدن نوع» (erasable syntax) با Node مستقیم اجرا می‌شوند.
- برای Rust، روی ویندوز `rustc` به لینکر MSVC (یا toolchain GNU با gcc) نیاز دارد.
- اگر زبان جدیدی اضافه شد، هم قالبش را در همین پوشه بگذار و هم به جدول بالا و به `scripts/problem_testing/run_problem_tests.py` اضافه‌اش کن.
- در ویندوز خروجی برنامه‌ها با UTF-8 خوانده می‌شود؛ از چاپ کاراکترهای غیر ASCII پرهیز کن یا خروجی را در UTF-8 نگه دار.
