# Men Kimman? · Mini App yangilanishi

## Server

Python va aiohttp uchun mavjud requirements.txt yetarli. Yangilanishda bot.py, index.html, league.py, spectator.py va cosmetics.py birga olinadi. Audio fayllarini almashtirish shart emas.

```bash
cd ~/menkimman-bot &&
git pull --ff-only origin main &&
python3 -m py_compile bot.py league.py spectator.py cosmetics.py &&
systemctl restart menkimman &&
systemctl is-active menkimman
```

## Qabul sinovi

- Ikki telefon va uchinchi hisob bilan bitta xona oching. Ikkinchi faol xona ochilmasligini tekshiring. Egasi chiqsa boshqaruv darhol, egasi uzilib qolsa boshqa faol a’zo ilovani ochiq tutganida 90 soniyadan keyin o‘tadi.
- Kutish vaqtida yakunlash, 5 daqiqalik avtomatik start va yolg‘iz qolgan xonaning bekor qilinishini tekshiring.
- Savolga ovoz berib ko‘ring. ✓ ovoz bergan, ◷ kutilayotgan a’zo. Rolni ovoz paytida almashtirib bo‘lmaydi. Bitta rolga maslahat bir marta sarflanadi.
- Xabarni chapga suring yoki ↩ ni bosing. Javob, reaksiya, yangi xabar tugmasi, yozish belgisi va internet qaytgandagi holatni tekshiring.
- Xona kodi bilan kuzatish rejimiga kiring. Unda faqat navbat, ismlar, vaqt va voqea turi chiqadi. Maxfiy rollar va chat matnlari ko‘rsatilmaydi.
- Yakunda MVP birinchi topgan o‘yinchi bo‘ladi. Podiumga faqat rolini topganlar kiradi. Savollarda reaksiyalar soni hisoblanadi. Vaqt raund boshidan to‘g‘ri taxmin yuborilguncha o‘lchanadi. Natija Telegram orqali ulashiladi.
- Revanshga har kim o‘zi qo‘shiladi. Barcha qolgan ishtirokchilar tasdiqlashi bilan yangi raund boshlanadi. Odatdagi qo‘lda va besh daqiqalik start ham ishlaydi.
- Profil ichida ketma-ket kirish bonusi kuniga 1–7 olmos, haftalik 10 o‘yin uchun 5 va 5 g‘alaba uchun 6 olmos. Tug‘ilgan kun bir marta oy-kun bilan belgilanadi. Yiliga bir marta 10 olmos beriladi. 29-fevral oddiy yillarda 28-fevralda hisoblanadi.
- Haftalik turnir dushanbadan boshlanadi. Eng ko‘p g‘alabaga ega barcha o‘yinchilar yangi haftada birinchi kirish yoki o‘yin natijasi paytida medal oladi. Reyting mavsumi bir kalendar oy. Yangi hisoblagichlar Toshkent vaqti bilan yuritiladi, eski kunlik topshiriqlar UTC bo‘yicha qoladi. 3 va 10 g‘alabada ochiladigan ramkalar yangilanishdan keyingi g‘alabalarga asoslanadi.
