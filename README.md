# android-build-tools

زیرساخت مرکزی GitHub Actions برای پروژه‌های Android (Gradle)، Flutter، Capacitor، Python و JavaScript.

## استفاده در یک پروژهٔ جدید

1. یک فایل از پوشهٔ [`templates/`](templates) را در `.github/workflows/` پروژه کپی کنید (برای اندروید: `android-build.yml`).
2. فایل را commit کنید. در تب **Actions** نام workflow را انتخاب و **Run workflow** را بزنید.
3. خروجی را از پایین صفحهٔ همان اجرا، بخش **Artifacts**، دانلود کنید.

پروژه اندرویدی باید Gradle wrapper (`gradlew`) را داشته باشد.

## Workflowها

| فایل | کار |
|---|---|
| `android.yml` | APK / AAB، نوع debug یا release، امضای اختیاری |
| `python.yml`, `node.yml` | نصب، تست، build |
| `extract.yml` | استخراج zip/tar/7z (نه rar) و تحویل به‌صورت Artifact |
| `extract-commit.yml` | استخراج و commit در مخزن (نیاز به `contents: write`) |
| `backup.yml` | پشتیبان کامل (git bundle + آرشیو کد)، یا فشرده‌سازی یک مسیر به zip/tar.gz/7z |
| `self-test.yml` | آزمایش خود این مخزن |

## پشتیبان و آرشیو در پروژه‌ها

`templates/archive-tools.yml` را کپی کنید. در Actions گزینهٔ **Archive and backup tools** را اجرا و `action` را انتخاب کنید:
`backup`، `compress`، `extract` (نتیجه در Artifacts)، `extract-and-commit` (در همان شاخه commit می‌کند).

## ورودی‌های android.yml

`project-type` (auto/gradle/flutter/capacitor)، `build-type`، `outputs` (apk/aab/both)، `working-directory`،
`java-version`، `flutter-version`، `node-version`، `gradle-module`، `flavor`، `extra-args`،
`test-command`، `pre-build`، `post-deps`، `post-build`، `artifact-name`، `retention-days`، `timeout-minutes`.

- ترتیب اجرا: checkout ← pre-build ← نصب ابزارها و وابستگی‌ها ← post-deps ← تست ← build ← امضا ← post-build ← آپلود.
- تست فقط وقتی اجرا می‌شود که `test-command` داده شود.
- `post-build` روی فایل‌های پوشهٔ `$OUT_DIR` کار می‌کند.

## تنظیمات مشترک

- پیش‌فرض‌ها داخل خود workflowهای همین مخزن‌اند.
- در هر مخزن می‌توانید Variableهای `BUILD_JAVA_VERSION`، `BUILD_FLUTTER_VERSION`، `BUILD_NODE_VERSION`، `BUILD_PYTHON_VERSION`
  را بسازید (Settings ← Secrets and variables ← Actions ← Variables). ورودی workflow بر Variable مقدم است.
- **محدودیت:** حساب شخصی GitHub، Secret یا Variable سراسری برای همهٔ مخازن ندارد (این امکان مخصوص Organization است).
  جایگزین: `scripts/set-secrets.sh` که Secretها را یک‌جا روی چند مخزن می‌گذارد. برای مخزن جدید دوباره اجرایش کنید.

## امضای Release

| Secret | مقدار |
|---|---|
| `KEYSTORE_BASE64` | فایل jks به صورت base64 |
| `KEYSTORE_PASSWORD` | رمز keystore |
| `KEY_ALIAS` | نام کلید |
| `KEY_PASSWORD` | رمز کلید (اختیاری؛ خالی = رمز keystore) |

ساخت کلید: `scripts/new-keystore.sh`، سپس `scripts/set-secrets.sh ~/android-signing.jks personal hashoom70/Habits ...`

- هرگز فایل jks یا رمز را commit نکنید؛ این مخزن عمومی است. از کلید نسخهٔ پشتیبان آفلاین نگه دارید.
- بدون کلید، build متوقف نمی‌شود: اگر پروژه خودش امضا کند همان می‌ماند، وگرنه APK با کلید موقت (`-testkey`) امضا می‌شود.
- APK با کلید موقت یا کلید debug روی نسخهٔ قبلی آپدیت نمی‌شود.
- تغییر کلید هم باعث می‌شود نسخهٔ نصب‌شده آپدیت نشود؛ اول از داده‌های برنامه پشتیبان بگیرید و حذفش کنید.
- AAB بدون کلید شخصی قابل ارسال به Google Play نیست.

## نسخه‌ها

فراخوانی‌ها به SHA کامل commit پین شده‌اند، پس تغییر `main` پروژه‌ها را خراب نمی‌کند.
برای به‌روزرسانی، SHA را در فایل workflow پروژه عوض کنید. Actionهای خارجی هم پین شده‌اند و Dependabot هر ماه پیشنهاد به‌روزرسانی می‌دهد.

## پروژه‌های آینده (Template Repository)

GitHub نمی‌تواند این تنظیمات را خودکار روی مخازن جدید اعمال کند. یک بار مخزنی مثل `android-app-template` بسازید،
`templates/android-build.yml` را در `.github/workflows/` آن بگذارید و در Settings گزینهٔ **Template repository** را فعال کنید.
از آن پس هنگام ساخت مخزن، آن را به‌عنوان Template انتخاب کنید. Secretها همراه Template کپی نمی‌شوند.

## افزودن قابلیت جدید

یک workflow با `on: workflow_call` اضافه کنید، حداقل `permissions` را بدهید، Actionها را با SHA پین کنید،
یک job آزمایشی در `self-test.yml` و در صورت نیاز یک فایل در `templates/` بگذارید.
