<div align="center">

# Software Engineering Lab

**آزمایشگاه مهندسی نرم‌افزار · شش پروژه با پایتون**

[![Software Engineering Lab CI](https://github.com/mohammad84sa/Software-Engineering-Lab/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/mohammad84sa/Software-Engineering-Lab/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-346C9C?style=flat-square&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/Desktop-Tkinter-6D42B9?style=flat-square)
![Scapy](https://img.shields.io/badge/Network-Scapy-116F73?style=flat-square)
![Test cases](https://img.shields.io/badge/unittest-77%20cases-344155?style=flat-square)

[نمونه‌های اجرا](docs/examples.md) · [منطق برنامه‌ها](docs/design.md) · [آزمون‌ها](docs/testing.md) · [کد اجرای مشترک](lab.py)

<a href="SNAKE_Python_exercise_03/README_FA.md"><img src="SNAKE_Python_exercise_03/preview_gameplay.png" width="510" alt="نمای بازی مار با امتیاز، صفحه بازی و نقشه کوچک"></a>

</div>

## راه‌اندازی سریع

در پوشهٔ اصلی، ترمینال را باز کنید. با فرمان اول فهرست تمرین‌ها باز می‌شود. فرمان دوم بدون نیاز به کارت شبکه، ۱۰۰ بستهٔ ساختگی را نمایش می‌دهد.

```powershell
py lab.py
py lab.py 2 --demo
```

در لینوکس و مک به‌جای `py` از `python3` استفاده کنید. اجرای مستقیم از داخل پوشهٔ هر تمرین نیز امکان‌پذیر است. برای برنامه‌های گرافیکی، پایتون باید Tkinter داشته باشد. با `py -m tkinter` می‌توانید باز شدن پنجرهٔ آزمایشی را بررسی کنید.

## فهرست تمرین‌ها

| تمرین و راهنما | قابلیت اصلی | اجرا از پوشهٔ اصلی | کد اصلی |
|---|---|---|---|
| ۰۱ · [پردازش آرایه](array_processor_pro/) | ۹۸ میانگین از ۱۰۰ عدد | `py lab.py 1` | [محاسبه](array_processor_pro/main.py) |
| ۰۲ · [نمایش بسته‌ها](network_packet_monitor/) | انتخاب کارت و نمایش مشخصات ۱۰۰ بسته | `py lab.py 2` | [تحلیل بسته](network_packet_monitor/network.py) |
| ۰۳ · [بازی مار](SNAKE_Python_exercise_03/README_FA.md) | کنترل دستی، مسیر‌یابی خودکار و رکورد | `py lab.py 3` | [بازی](SNAKE_Python_exercise_03/snake.py) |
| ۰۴ · [رمز عبور](password_lab/) | بررسی پنج شرط و پیشنهاد رمز | `py lab.py 4` | [قواعد](password_lab/passwords.py) |
| ۰۵ · [حدس عدد](number_guessing/) | سه سطح، راهنمای حدس و شروع مجدد | `py lab.py 5` | [مدل بازی](number_guessing/guessing.py) |
| ۰۶ · [پارکینگ](parking_lab/) | ثبت ورود، صدور رسید و محاسبهٔ تخفیف | `py lab.py 6` | [تعرفه و ذخیره‌سازی](parking_lab/parking.py) |

برای باز کردن پنجرهٔ گرافیکی، به فرمان هر تمرین `--gui` اضافه کنید. مثلاً `py lab.py 6 --gui` فرم پارکینگ را باز می‌کند. بازی مار از ترمینال راه‌اندازی می‌شود و در پنجرهٔ Tkinter اجرا می‌شود.

<details>
<summary>نمای منو و کنترل خودکار بازی مار</summary>

<p align="center">
<img src="SNAKE_Python_exercise_03/preview_menu.png" width="47%" alt="منوی بازی">
<img src="SNAKE_Python_exercise_03/preview_auto.png" width="47%" alt="کنترل خودکار">
</p>

برای شروع Enter، برای فعال کردن کنترل خودکار T و برای بازگشت به کنترل دستی یکی از کلیدهای جهت‌دار را بزنید.

</details>

## دریافت زندهٔ بسته‌ها

برای تمرین دوم، در ویندوز [Npcap](https://npcap.com/#download) را نصب کنید. سپس در پوشهٔ اصلی فرمان‌های زیر را اجرا کنید و شمارهٔ کارت فعال را وارد کنید.

```powershell
py -m pip install -r network_packet_monitor/requirements.txt
py lab.py 2
```

فقط روی شبکهٔ مجاز کار کنید. در بعضی سیستم‌ها دسترسی Administrator لازم است. بسته‌های قابل مشاهده بسته به درایور می‌توانند ورودی یا خروجی باشند. برای ارائهٔ عمومی از داده‌های ساختگی استفاده کنید تا آدرس‌های واقعی منتشر نشوند.

## بررسی خودکار

پس از نصب Scapy، فرمان زیر هر شش مجموعه آزمون و آزمون‌های یکپارچه را اجرا می‌کند. در حالت سخت‌گیرانه، رد شدن یا اجرا نشدن حتی یک آزمون، نتیجه را ناموفق می‌کند.

```powershell
py run_tests.py --strict
```

[گردش کار GitHub Actions](.github/workflows/tests.yml) برای پایتون ۳٫۱۰، ۳٫۱۲ و ۳٫۱۳ تنظیم شده است. تعداد آزمون‌های بالای صفحه ثابت است. نتیجهٔ اجرای هر نسخه در بخش Actions مخزن ثبت می‌شود.
