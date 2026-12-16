# Yangilash
Bu arxiv Stage 48 asosidagi to‘liq loyiha. Oldingi arxivlarni birlashtirish kerak emas.
GitHub repozitoriyga arxivdagi kod, HTML, modullar va audio papkasini yuklang. Serverdagi .env, stats.json, stats_backup.json, recovery fayllari, zaxiralar va venv saqlansin. Avval zaxira oling; faol o‘yinlar tugagach yangilang.
Serverda:
```
cd ~/menkimman-bot
git pull --ff-only origin main
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python -m unittest discover -q
./venv/bin/python -m py_compile bot.py
systemctl restart menkimman
systemctl status menkimman --no-pager
journalctl -u menkimman -n 50 --no-pager
```
Bu yakuniy ishlab chiqarish sertifikati emas: haqiqiy Telegram, audio va server yuklama sinovlari zarur.
