# KERASEH Swap Bot 🤖

یک ربات تلگرام پیشرفته برای تبدیل امن و سریع ارزهای دیجیتال در شبکه TON.

## ✨ ویژگی‌های اصلی

- 🔗 **اتصال امن کیف‌پول**: پشتیبانی از TonConnect برای اتصال کیف‌پول‌های TON
- 💱 **تبدیل ارز**: تبدیل TON، USDT و KRA با نرخ‌های لحظه‌ای
- 🛡️ **امنیت بالا**: محافظت از دسترسی خارج از تلگرام
- 📊 **پنل ادمین**: مدیریت کامل کاربران و تنظیمات
- 🌐 **وب‌اپلیکیشن**: رابط کاربری مدرن برای تجربه بهتر
- 🗄️ **دیتابیس کامل**: ذخیره‌سازی امن تمام اطلاعات

## 🏗️ معماری پروژه

```
kera/
├── bot/                    # ربات تلگرام
│   ├── handlers/          # دستورات ربات
│   ├── keyboards/         # کیبوردهای تعاملی
│   ├── middlewares/       # میان‌افزارها
│   └── main.py           # نقطه ورود ربات
├── src/                   # وب‌اپلیکیشن Next.js
│   ├── app/              # صفحات و layout ها
│   ├── components/       # کامپوننت‌های UI
│   ├── services/         # سرویس‌های TON
│   └── database/         # مدیریت دیتابیس
├── database_schema.sql   # اسکیمای دیتابیس
├── requirements.txt      # وابستگی‌های Python
└── setup.py             # اسکریپت راه‌اندازی
```

## 🚀 نصب و راه‌اندازی

### پیش‌نیازها

- Python 3.8+
- Node.js 18+
- PostgreSQL (اختیاری - SQLite برای توسعه)
- حساب تلگرام و Bot Token

### راه‌اندازی خودکار

```bash
# کلون کردن پروژه
git clone https://github.com/your-username/kera-swap-bot.git
cd kera-swap-bot

# اجرای اسکریپت راه‌اندازی
python setup.py
```

### راه‌اندازی دستی

#### 1. نصب وابستگی‌ها

```bash
# Python dependencies
pip install -r requirements.txt

# Node.js dependencies
npm install
```

#### 2. تنظیم متغیرهای محیطی

```bash
# کپی کردن فایل نمونه
cp env.example .env

# ویرایش فایل .env
nano .env
```

#### 3. راه‌اندازی دیتابیس

```bash
# برای PostgreSQL
createdb kera_swap
psql kera_swap < database_schema.sql

# برای SQLite (توسعه)
python -c "from database.connection import init_database; import asyncio; asyncio.run(init_database())"
```

#### 4. راه‌اندازی ربات

```bash
# اجرای ربات
python start_bot.py

# یا با webhook
python start_bot.py --mode webhook
```

#### 5. راه‌اندازی وب‌اپلیکیشن

```bash
# اجرای وب‌اپلیکیشن
python start_web.py

# یا مستقیماً
npm run dev
```

## ⚙️ پیکربندی

### متغیرهای محیطی مهم

```env
# ربات تلگرام
TELEGRAM_BOT_TOKEN=your_bot_token_here

# دیتابیس
DATABASE_URL=postgresql://user:pass@localhost:5432/kera_swap

# شبکه TON
TON_RPC_ENDPOINT=https://toncenter.com/api/v2/jsonRPC

# ادمین
ADMIN_TELEGRAM_ID=123456789
```

### تنظیم ربات تلگرام

1. ربات جدید در [@BotFather](https://t.me/botfather) ایجاد کنید
2. توکن ربات را در `.env` قرار دهید
3. دستورات ربات را تنظیم کنید:

```
start - شروع و خوشامدگویی
help - راهنمای استفاده
swap - شروع فرآیند تبدیل ارز
wallet - مدیریت کیف‌پول
balance - مشاهده موجودی
history - تاریخچه تراکنش‌ها
admin - پنل ادمین
```

## 🎯 استفاده

### دستورات ربات

- `/start` - شروع و خوشامدگویی
- `/help` - راهنمای کامل
- `/swap` - شروع تبدیل ارز
- `/wallet` - مدیریت کیف‌پول
- `/balance` - مشاهده موجودی
- `/history` - تاریخچه تراکنش‌ها
- `/admin` - پنل ادمین (فقط ادمین‌ها)

### فرآیند تبدیل ارز

1. کیف‌پول TON خود را متصل کنید
2. دستور `/swap` را ارسال کنید
3. ارز مبدأ و مقصد را انتخاب کنید
4. مقدار مورد نظر را وارد کنید
5. جزئیات تراکنش را بررسی و تأیید کنید

## 🛡️ امنیت

### محافظت از دسترسی خارج از تلگرام

پروژه شامل سیستم محافظتی پیشرفته است که:

- دسترسی خارج از تلگرام را مسدود می‌کند
- اطلاعات کاربری را امن نگه می‌دارد
- از حملات غیرمجاز جلوگیری می‌کند

### ویژگی‌های امنیتی

- ✅ احراز هویت کاربران
- ✅ رمزنگاری اطلاعات حساس
- ✅ محدودیت نرخ درخواست
- ✅ لاگ‌گیری کامل عملیات
- ✅ محافظت از دسترسی غیرمجاز

## 📊 پنل ادمین

### دسترسی به پنل ادمین

```bash
# تنظیم کاربر به عنوان ادمین
python -c "
from database.connection import make_user_admin
import asyncio
asyncio.run(make_user_admin(user_id))
"
```

### امکانات پنل ادمین

- 👥 مدیریت کاربران
- 💱 مدیریت ارزها
- 📊 آمار و گزارش‌ها
- ⚙️ تنظیمات سیستم
- 🔍 لاگ‌های سیستم

## 🧪 تست

### اجرای تست‌ها

```bash
# تست‌های Python
python -m pytest tests/ -v

# تست کامل پروژه
python test_project.py

# تست ربات
python -m pytest bot/tests/ -v
```

### تست‌های موجود

- ✅ تست اتصال دیتابیس
- ✅ تست سرویس TON
- ✅ تست اسمارت کانترکت
- ✅ تست ربات تلگرام
- ✅ تست وب‌اپلیکیشن

## 🚀 استقرار

### استقرار با Docker

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "start_bot.py"]
```

### استقرار با systemd

```ini
# /etc/systemd/system/kera-bot.service
[Unit]
Description=KERASEH Swap Bot
After=network.target

[Service]
Type=simple
User=bot
WorkingDirectory=/opt/kera-swap-bot
ExecStart=/usr/bin/python3 start_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## 📈 مانیتورینگ

### لاگ‌ها

```bash
# مشاهده لاگ‌های ربات
tail -f bot.log

# مشاهده لاگ‌های وب‌اپلیکیشن
tail -f logs/web.log
```

### متریک‌ها

- تعداد کاربران فعال
- تعداد تراکنش‌های انجام شده
- نرخ موفقیت تراکنش‌ها
- حجم کل تراکنش‌ها

## 🤝 مشارکت

### گزارش باگ

لطفاً باگ‌ها را در [Issues](https://github.com/your-username/kera-swap-bot/issues) گزارش دهید.

### درخواست ویژگی

برای درخواست ویژگی‌های جدید، از [Discussions](https://github.com/your-username/kera-swap-bot/discussions) استفاده کنید.

## 📄 مجوز

این پروژه تحت مجوز MIT منتشر شده است. برای جزئیات بیشتر فایل [LICENSE](LICENSE) را مطالعه کنید.

## 📞 پشتیبانی

- 📧 ایمیل: support@kera-swap.com
- 💬 تلگرام: [@kera_support](https://t.me/kera_support)
- 📖 مستندات: [docs.kera-swap.com](https://docs.kera-swap.com)

## 🙏 تشکر

- [TON Foundation](https://ton.org/) برای شبکه TON
- [TonConnect](https://github.com/ton-connect) برای اتصال کیف‌پول
- [Aiogram](https://github.com/aiogram/aiogram) برای فریم‌ورک ربات
- [Next.js](https://nextjs.org/) برای فریم‌ورک وب

---

**⚠️ هشدار**: این نرم‌افزار برای اهداف آموزشی و توسعه ارائه شده است. قبل از استفاده در محیط تولید، امنیت و عملکرد آن را به دقت بررسی کنید.