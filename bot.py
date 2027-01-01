import league
import performance
import rewards
import uuid
import recovery
import logging
import economy
from cosmetics import visible_cosmetics, equip
from room_themes import normalize_theme
import backups
import diagnostics
import owner_tools
import upgrade
import role_editor
import center
import asyncio
import hashlib
import hmac
import html
import json
import os
import random
import time
import urllib.parse

from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    WebAppInfo,
)

# ================= KONFIGURATSIYA =================
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
OWNER_ID = int(os.getenv("OWNER_ID", "7035865163"))
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://178.62.249.106.sslip.io")
WEB_HOST = os.getenv("WEB_HOST", "0.0.0.0")
WEB_PORT = int(os.getenv("WEB_PORT", "8080"))

TURN_TIMEOUT = 40
VOTE_TIMEOUT = 20
MAX_MISSED_TURNS = 3
STATS_FILE = "stats.json"

GROUP_URL = "https://t.me/menkimmanofficial"
BONUS_CHANNEL_CHAT = "@menkimman1oyini"
BONUS_GROUP_CHAT = "@menkimmanofficial"
SUB_BONUS_DIAMONDS = 50
DAILY_BONUS_DIAMONDS = 20
DAILY_COOLDOWN_SEC = 86400

WIN_DIAMONDS = 5
HINT_COST = WIN_DIAMONDS * 2
REROLL_COST = 20
DOUBLE_COST = 25

TITLES_CATALOG: list[tuple[str, str, int]] = [
    ("experienced", "🥉 Tajribali o‘yinchi", 100),
    ("detective", "🥈 Master Detektiv", 300),
    ("legend", "🥇 Afsona", 700),
    ("vip", "👑 VIP Qirol / Qirolicha", 1500),
]

# ================= ASOSIY ROLLAR BAZASI =================
ROLES: list[tuple[str, str, str]] = [
    # ================= 1. MULTIK QAHRAMONLARI =================
    ("Shrek", "Botqoqda yashovchi yashil ulkan mahluq (multfilm qahramoni).", "general"),
    ("Eshak (Shrek)", "Shrekning sergap va kulgili sadoqatli do‘sti.", "general"),
    ("Malika Fiona", "Shrekning rafiqasi, kunduzi malika, kechasi yashil mahluq.", "general"),
    ("Etik kiygan mushuk", "Qilichboz va ayyor mushuk (Shrek multfilmidan).", "general"),
    ("Simba", "«Qirol Sher» multfilmidagi sher podshoh.", "general"),
    ("Mufasa", "Simbaning otasi, donishmand sher qirol.", "general"),
    ("Timon", "«Hakuna Matata» shiori bilan yashovchi quvnoq merkat.", "general"),
    ("Pumba", "Timonning eng yaqin do‘sti bo‘lgan quvnoq to‘ng‘izcha.", "general"),
    ("Elza (Muz yurak)", "Muz va qor kuchiga ega malika.", "general"),
    ("Anna (Muz yurak)", "Elzaning quvnoq va jasur singlisi.", "general"),
    ("Olaf (Qor odam)", "«Muz yurak» multfilmidagi quvnoq qor odam.", "general"),
    ("Rapunsel", "Juda uzun tillarang sochli multfilm malikasi.", "general"),
    ("Zolushka", "Sehrli billur tuflisi bilan mashhur ertak malikasi.", "general"),
    ("Oppog‘oy", "Yetti gnom bilan yashagan mashhur ertak malikasi.", "general"),
    ("Alovuddin", "Sehrli chiroq va uchuvchi gilam egasi.", "general"),
    ("Jin (Alovuddin)", "Sehrli chiroqdan chiqadigan quvnoq va qudratli ruh.", "general"),
    ("Moana", "Okean bo‘ylab sayohatga chiqqan jasur qiz.", "general"),
    ("Tom (Tom va Jerri)", "Jerrini tuta olmaydigan mashhur kulrang mushuk.", "general"),
    ("Jerri (Tom va Jerri)", "Tomni doim dog‘da qoldiradigan aqlli sichqoncha.", "general"),
    ("Spanch Bob", "Dengiz ostida yashovchi sariq gubka.", "general"),
    ("Mikki Maus", "Disney studiyasining eng mashhur sichqoncha qahramoni.", "general"),
    ("Donald Dak", "Tez jahli chiqadigan mashhur oq o‘rdak.", "general"),
    ("Skrudj Makdak", "Tilla tangalarga to‘la xazinasi bor juda boy o‘rdak.", "general"),
    ("Vini Pux", "Asalni yaxshi ko‘radigan yumshoq ayiqcha.", "general"),
    ("Po (Kung-fu Panda)", "Kung-fu ustasi bo‘lgan semiz va quvnoq panda.", "general"),
    ("Usta Shifu", "Poni kung-fu‘ga o‘rgatgan ustoz.", "general"),
    ("Usta Ugvey", "«Kung-fu Panda»dagi donishmand keksa toshbaqa.", "general"),
    ("Tay Lung", "Usta Shifuning sobiq shogirdi, qamoqdan qochgan qudratli qor qoploni (1-qism yovuzi).", "general"),
    ("Lord Shen", "To‘p qurollari yaratgan va pandalarga qarshi chiqqan ayyor oq tovus (2-qism yovuzi).", "general"),
    ("General Kay", "Ruhlar olamidan qaytib, ustalarning chi kuchini o‘g‘irlagan yashil ko‘zli yovuz ho‘kiz (3-qism yovuzi).", "general"),
    ("Chaqmoq Makvin", "«Tachki» multfilmidagi 95-raqamli poygachi mashina.", "general"),
    ("Metr (Tachki)", "Makvinning sodiq evakuator do‘sti.", "general"),
    ("Vudi (O‘yinchoqlar tarixi)", "Kovboy shlyapali o‘yinchoq yetakchi.", "general"),
    ("Bazz Layter", "Kosmik reynjer o‘yinchog‘i.", "general"),
    ("Nemo", "Okeanda yo‘qolib qolgan kichkina baliqcha.", "general"),
    ("Remi (Ratatuy)", "Parijda oshpaz bo‘lishni orzu qilgan kalamush.", "general"),
    ("Sher Aleks (Madagaskar)", "Nyu-York hayvonot bog‘ining yulduzi bo‘lgan sher.", "general"),
    ("Zebra Marti", "Aleksning eng yaqin do‘sti bo‘lgan zebra.", "general"),
    ("Begemot Gloriya", "«Madagaskar» multfilmidagi quvnoq begemot.", "general"),
    ("Jirafa Melman", "«Madagaskar» multfilmidagi uzun bo‘yinli jirafa.", "general"),
    ("Qirol Julian", "Lemurlar qiroli, raqsni yaxshi ko‘radigan qahramon.", "general"),
    ("Sid (Muzlik davri)", "Gapdon va kulgili dangasa jonivor.", "general"),
    ("Yong‘oqchi olmaxon Skrat", "Doim yong‘oq ortidan quvib yuradigan olmaxon.", "general"),
    ("Minyon", "Sariq, kichkina va kulgili multfilm jonzoti.", "general"),
    ("Masha (Masha va Ayiq)", "Ayiqqa tinchlik bermaydigan sho‘x qizaloq.", "general"),
    ("Ayiq (Masha va Ayiq)", "Mashaning mehribon va sabrli do‘sti.", "general"),
    ("Bo‘ri (Nu, pogodi!)", "Quyonni quvadigan mashhur multfilm qahramoni.", "general"),
    ("Quyon (Nu, pogodi!)", "Bo‘ridan doim qochib qutuladigan mashhur multfilm qahramoni.", "general"),
    ("Gargamel", "Smurflarni tutmoqchi bo‘ladigan kulgili va ayyor jodugar.", "general"),
    ("Smurf ota", "Smurflar qishlog‘ining oqsoqol va donishmand rahbari.", "general"),
    ("Sonik", "Yashin tezligida yuguradigan ko‘k tipratikan.", "general"),
    ("Pikachu", "Elektr kuchiga ega eng mashhur sariq pokemon.", "general"),
    ("Naruto", "Xokage bo‘lishni orzu qilgan mashhur anime ninja.", "general"),
    ("Ben 10", "Sehrli soati orqali o‘zga sayyoraliklarga aylanadigan bola.", "general"),
    ("Garfild", "Lazanyani yaxshi ko‘radigan dangasa sariq mushuk.", "general"),
    ("Pinokkio (Buratino)", "Yolg‘on gapirsa burni uzayadigan yog‘och bola.", "general"),
    ("Malefisenta", "Sehrli qora kuchga ega mashhur ertak yovuzi.", "general"),
    ("Skar (Qirol Sher)", "Simbaning amakisi, taxtni tortib olmoqchi bo‘lgan ayyor sher.", "general"),

    # ================= 2. KINO VA KOMIKS QAHRAMONLARI =================
    ("O‘rgimchak odam", "Devorlarga tirmashadigan va to‘r otadigan mashhur superqahramon.", "general"),
    ("Batman", "Ko‘rshapalak niqobli Gotem qahramoni.", "general"),
    ("Joker", "Batmanning eng mashhur kulgili va xavfli dushmani.", "general"),
    ("Supermen", "Ucha oladigan va lazer ko‘zli superqahramon.", "general"),
    ("Mo‘jiza ayol (Wonder Woman)", "Kuchli va jasur superqahramon ayol.", "general"),
    ("Flesh (The Flash)", "Yashin tezligida yugura oladigan superqahramon.", "general"),
    ("Akvamen", "Dengizlar hukmdori bo‘lgan superqahramon.", "general"),
    ("Temir odam (Iron Man)", "Maxsus temir kostyumli milliarder ixtirochi.", "general"),
    ("Kapitan Amerika", "Qalqonli superaskar.", "general"),
    ("Tor", "Molnir bolg‘asiga ega momaqaldiroq xudosi.", "general"),
    ("Xalk", "Jahli chiqqanda ulkan yashil maxluqqa aylanadigan qahramon.", "general"),
    ("Qora beva (Black Widow)", "Mohir josus va jangchi ayol.", "general"),
    ("Tanos", "Cheksizlik toshlarini yig‘moqchi bo‘lgan ulkan yovuz qahramon.", "general"),
    ("Venom", "O‘tkir tishli va qora simbiot bilan birlashgan qahramon.", "general"),
    ("Doktor Strenj", "Sehr va mistik kuchlarga ega qahramon.", "general"),
    ("Qora pantera", "Vakanda qiroli va superqahramon.", "general"),
    ("Rosomaxa (Wolverine)", "Temir tirnoqlarga ega mashhur qahramon.", "general"),
    ("Garri Potter", "Peshonasida chaqmoq chandig‘i bor yosh sehrgar.", "general"),
    ("Germiona Greynjer", "Xogvartsning eng bilimdon va aqlli o‘quvchisi.", "general"),
    ("Ron Uizli", "Garri Potterning eng yaqin do‘sti.", "general"),
    ("Albus Dambldor", "Xogvartsning donishmand direktori.", "general"),
    ("Lord Voldemort", "Garri Potterning asosiy yovuz dushmani.", "general"),
    ("Merlin", "Buyuk afsonaviy sehrgar, Qirol Arturning ustozi.", "general"),
    ("Qirol Artur", "Ekskalibur qilichi va Davra stoli ritsarlari afsonaviy qiroli.", "general"),
    ("Kapitan Jek Chittak", "«Karib dengizi qaroqchilari»dagi mashhur kapitan.", "general"),
    ("Terminator", "Kelajakdan kelgan temir robot («I’ll be back»).", "general"),
    ("Jeyms Bond (007)", "Eng mashhur maxfiy agent.", "general"),
    ("Sherlok Xolms", "Mantiq bilan jinoyatlarni ochuvchi mashhur izquvar.", "general"),
    ("Jek (Titanik)", "«Titanik» kemasidagi mashhur yosh yigit.", "general"),
    ("Rouz (Titanik)", "«Titanik» kemasidagi boy oila qizi.", "general"),
    ("Mister Bin", "Kamgap, ammo kulgili vaziyatlarga tushadigan komik qahramon.", "general"),
    ("Kevin (Uyda yolg‘iz)", "Uyda yolg‘iz qolib o‘g‘rilarga tuzoq qo‘ygan bolakay.", "general"),
    ("Villi Vonka", "Sehrli shokolad fabrikasi egasi.", "general"),
    ("Neo (Matritsa)", "«Matritsa» filmidagi bosh qahramon.", "general"),
    ("Jon Uik", "Mashhur jangari film qahramoni.", "general"),
    ("Sulton Sulaymon", "Usmonli imperiyasining mashhur sultoni (serial/tarix).", "general"),
    ("Xurram Sulton", "Usmonli imperiyasining mashhur malikasi, Sulton Sulaymonning rafiqasi.", "general"),

    # ================= 3. MASHHUR SHAXSLAR VA AKTYORLAR =================
    ("Amir Temur", "Buyuk sarkarda va Sohibqiron.", "general"),
    ("Alisher Navoiy", "Buyuk o‘zbek shoiri va mutafakkiri.", "general"),
    ("Zahiriddin Muhammad Bobur", "Shoir, sarkarda va Boburiylar saltanati asoschisi.", "general"),
    ("Mirzo Ulug‘bek", "Buyuk astronom va olim.", "general"),
    ("Abu Ali ibn Sino", "Buyuk tabib va qomusiy olim.", "general"),
    ("Al-Xorazmiy", "Algebra faniga asos solgan buyuk olim.", "general"),
    ("Jaloliddin Manguberdi", "Xorazmning jasur hukmdori va sarkardasi.", "general"),
    ("Chingizxon", "Mo‘g‘ul imperiyasi asoschisi.", "general"),
    ("Aleksandr Makedonskiy (Iskandar Zulqarnayn)", "Dunyoning katta qismini zabt etgan mashhur yunon sarkardasi.", "general"),
    ("Yuliy Sezar", "Qadimgi Rimning eng mashhur sarkardasi va hukmdori.", "general"),
    ("Avraam Linkoln", "AQShda qullikni bekor qilgan mashhur prezident.", "general"),
    ("Jorj Vashington", "AQShning birinchi prezidenti.", "general"),
    ("Mahatma Gandi", "Hindiston mustaqilligi uchun tinch yo‘l bilan kurashgan yetakchi.", "general"),
    ("Arximed", "«Evrika!» deya mashhur bo‘lgan qadimgi yunon olimi.", "general"),
    ("Kristofor Kolumb", "Amerikani kashf etgan mashhur dengiz sayyohi.", "general"),
    ("Napoleon Bonapart", "Mashhur fransuz imperatori va sarkardasi.", "general"),
    ("Adolf Gitler", "Ikkinchi jahon urushi davridagi Germaniya rahbari.", "general"),
    ("Kleopatra", "Qadimgi Misrning mashhur malikasi.", "general"),
    ("Ilon Mask", "Tesla, SpaceX va X rahbari, mashhur milliarder.", "general"),
    ("Bill Geyts", "Microsoft asoschisi.", "general"),
    ("Stiv Jobs", "Apple va iPhone yaratuvchisi.", "general"),
    ("Mark Tsukerberg", "Facebook va Instagram rahbari.", "general"),
    ("Pavel Durov", "Telegram messenjeri asoschisi.", "general"),
    ("Albert Eynshteyn", "Mashhur fizik olim.", "general"),
    ("Isroil Nyuton", "Tortishish qonunini ochgan buyuk olim.", "general"),
    ("Nikola Tesla", "Elektr sohasidagi mashhur ixtirochi.", "general"),
    ("Leonardo da Vinchi", "«Mona Liza»ni chizgan buyuk rassom va ixtirochi.", "general"),
    ("Yuriy Gagarin", "Koinotga uchgan birinchi inson.", "general"),
    ("Maykl Jekson", "«Pop qiroli» deb tanilgan afsonaviy qo‘shiqchi.", "general"),
    ("Teylor Svift", "Dunyoning eng mashhur zamonaviy pop qo‘shiqchilaridan biri.", "general"),
    ("Shakira", "Mashhur kolumbiyalik qo‘shiqchi.", "general"),
    ("Eminem", "Eng mashhur reper va qo‘shiqchi.", "general"),
    ("Robert Dauni (kichik)", "«Temir odam» va «Sherlok Xolms» rollari bilan mashhur aktyor.", "general"),
    ("Leonardo Di Kaprio", "«Titanik» yulduzi bo‘lgan mashhur aktyor.", "general"),
    ("Jonni Depp", "Jek Chittak rolini o‘ynagan mashhur aktyor.", "general"),
    ("Tom Kruz", "«Uddalab bo‘lmas topshiriq» filmlari yulduzi.", "general"),
    ("Uill Smit", "«Erkaklar qora libosda» va mashhur filmlar aktyori.", "general"),
    ("Bred Pitt", "«Troya» va «Jang klubi» filmlari yulduzi.", "general"),
    ("Tom Xolland", "Zamonaviy mashhur yosh aktyor.", "general"),
    ("Zendaya", "Zamonaviy mashhur yosh aktrisa.", "general"),
    ("Jeki Chan", "Kulgili jangovar filmlar va tryuklar ustasi.", "general"),
    ("Bryus Li", "Kung-fu filmlarining afsonaviy yulduzi.", "general"),
    ("Dueyn Jonson (Skala)", "«Forsaj» va sarguzasht filmlar yulduzi.", "general"),
    ("Charli Chaplin", "Ovozsiz kino davrining buyuk komik aktyori.", "general"),
    ("Anjelina Joli", "Mashhur amerikalik kino aktrisasi.", "general"),
    ("Shohrux Xon", "Bollivudning «Qiroli» deb ataladigan mashhur hind aktyori.", "general"),
    ("Burak O‘zchivit", "Turk seriallari orqali juda mashhur bo‘lgan aktyor.", "general"),
    ("Ulug‘bek Qodirov", "O‘zbek kinosining eng taniqli aktyorlaridan biri.", "general"),
    ("Alisher Uzoqov", "Mashhur o‘zbek aktyori va rejissyori.", "general"),
    ("Adiz Rajabov", "Mashhur o‘zbek kino va teatr aktyori.", "general"),
    ("Hojiboy Tojiboyev", "Mashhur o‘zbek so‘z ustasi va qiziqchisi.", "general"),
    ("Sherali Jo‘rayev", "Afsonaviy o‘zbek hofizi va qo‘shiqchisi («Karvon», «O‘zbegim»).", "general"),
    ("Yulduz Usmonova", "O‘zbekiston xalq artisti, eng mashhur estrada qo‘shiqchilaridan biri.", "general"),
    ("Ozodbek Nazarbekov", "Mashhur o‘zbek qo‘shiqchisi va san’at arbobi.", "general"),
    ("Shohruhxon", "Mashhur o‘zbek estrada qo‘shiqchisi va aktyori.", "general"),
    ("Ulug‘bek Rahmatullayev", "Ko‘plab xit qo‘shiqlar ijrochisi bo‘lgan mashhur xonanda.", "general"),
    ("Rayhon", "Mashhur o‘zbek estrada xonandasi.", "general"),
    ("Munisa Rizayeva", "Mashhur o‘zbek estrada qo‘shiqchisi.", "general"),
    ("Botir Qodirov", "Ta’sirli qo‘shiqlari bilan tanilgan o‘zbek xonandasi.", "general"),
    ("Hamdam Sobirov", "Zamonaviy o‘zbek xit qo‘shiqlarining mashhur ijrochisi.", "general"),
    ("Jaloliddin Ahmadaliyev", "Xalq orasida juda mashhur bo‘lgan o‘zbek qo‘shiqchisi.", "general"),
    ("Konsta", "Mashhur o‘zbek rep ijrochisi.", "general"),
    ("Shoxrux (Repper)", "O‘zbek rep olamining eng taniqli ijrochilaridan biri.", "general"),
    ("MrBeast", "Ulkan budjetli, qimmatbaho va g‘alati chaqiruv videolar bilan mashhur youtuber.", "general"),
    ("Khaby Lame", "Hech gapirmasdan, kulgili mimika bilan murakkab ishlarni soddalashtirib ko‘rsatadigan mashhur ijodkor.", "general"),
    ("IShowSpeed", "Juda hissiyotli reaksiyalari va futbolga muhabbati bilan mashhur strimer.", "general"),

    # ================= 4. KUNDALIK NARSALAR VA BUYUMLAR =================
    ("Smartfon (Telefon)", "Hamma har kuni qo‘lidan qo‘ymaydigan aloqa va internet qurilmasi.", "general"),
    ("Noutbuk", "Olib yurishga qulay shaxsiy kompyuter.", "general"),
    ("Televizor", "Kino, futbol va ko‘rsatuvlar ko‘riladigan ekranli qurilma.", "general"),
    ("Muzlatkich (Xolodilnik)", "Oziq-ovqatlarni sovuq holda saqlaydigan oshxona texnikasi.", "general"),
    ("Kir yuvish mashinasi", "Kiyimlarni avtomatik yuvib beradigan maishiy texnika.", "general"),
    ("Changyutkich", "Uydagi chang va kirlarni tortib tozalaydigan qurilma.", "general"),
    ("Konditsioner", "Xona havosini sovitadigan yoki isitadigan qurilma.", "general"),
    ("Dazmol", "G‘ijimlangan kiyimlarni tekislaydigan maishiy buyum.", "general"),
    ("Choynak", "Choy damlanadigan yoki suv qaynatiladigan idish.", "general"),
    ("Qozon", "Osh va turli ovqatlar pishiriladigan katta idish.", "general"),
    ("O‘zbek oshi (Palov)", "O‘zbekistonning eng mashhur milliy taomi.", "general"),
    ("Somsa", "Tandirda pishiriladigan mazali xamirli taom.", "general"),
    ("Shashlik", "Ko‘mir cho‘g‘ida pishiriladigan mazali kabob.", "general"),
    ("Kofe (Qahva)", "Ertalab ko‘pchilik ichadigan tetiklantiruvchi issiq ichimlik.", "general"),
    ("Muzqaymoq", "Issiq kunda hamma yaxshi ko‘radigan sovuq shirinlik.", "general"),
    ("Shokolad", "Kakaodan tayyorlanadigan eng mashhur shirinlik.", "general"),
    ("Pitsa", "Pishloqli dumaloq mashhur taom.", "general"),
    ("Burger", "Ikki bulochka orasiga kotlet solib tayyorlanadigan taom.", "general"),
    ("Tarvuz", "Yozda pishadigan, ichi qizil va suvli katta poliz ekini.", "general"),
    ("Banan", "Sariq po‘stloqli shirin tropik meva.", "general"),
    ("Samolyot", "Osmonda uchadigan tezkor yo‘lovchi transporti.", "general"),
    ("Poyezd", "Temir yo‘lda yuradigan uzun transport.", "general"),
    ("Avtomobil (Mashina)", "To‘rt g‘ildirakli eng keng tarqalgan transport vositasi.", "general"),
    ("Velosiped", "Ikki g‘ildirakli, pedal bosib haydaladigan transport.", "general"),
    ("Metro", "Yer ostida harakatlanadigan tezkor shahar poyezdi.", "general"),
    ("Kema", "Dengiz va okeanlarda suzadigan ulkan transport.", "general"),
    ("Gitara", "Torli mashhur musiqa asbobi.", "general"),
    ("Pianino", "Oq va qora klavishli musiqa asbobi.", "general"),
    ("Quloqchin (Naushnik)", "Musiqa eshitish uchun quloqqa taqiladigan qurilma.", "general"),
    ("Fotoapparat", "Rasmga oladigan qurilma.", "general"),
    ("Shaxmat", "64 katakli taxtada o‘ynaladigan aql o‘yini.", "general"),
    ("Futbol to‘pi", "Oyoq bilan tepib o‘ynaladigan dumaloq sport to‘pi.", "general"),
    ("Krossovka", "Sport va kundalik kiyish uchun qulay oyoq kiyim.", "general"),
    ("Qo‘l soati", "Vaqtni ko‘rsatadigan, bilakka taqiladigan buyum.", "general"),
    ("Quyosh ko‘zoynagi", "Ko‘zni quyosh nuridan himoya qiladigan aksessuar.", "general"),
    ("Soyabon (Zontik)", "Yomg‘ir va qordan saqlaydigan ochilib-yopiladigan buyum.", "general"),
    ("Kalit", "Eshik va qulflarni ochadigan metall buyum.", "general"),
    ("Ko‘zgu (Oyna)", "O‘z aksingizni ko‘rsatadigan shisha buyum.", "general"),
    ("Yostiq", "Uxlaganda bosh ostiga qo‘yiladigan yumshoq buyum.", "general"),
    ("Kitob", "O‘qish va bilim olish uchun sahifalardan iborat buyum.", "general"),
    ("Ruchka", "Qog‘ozga yozish uchun ishlatiladigan qurol.", "general"),
    ("Qaychi", "Qog‘oz yoki mato kesadigan ikki tig‘li asbob.", "general"),
    ("Tish cho‘tkasi", "Har kuni ertalab va kechqurun tish tozalaydigan buyum.", "general"),
    ("Sovun", "Qo‘l va yuz yuvish uchun ko‘piradigan vosita.", "general"),
    ("Sumka (Ryukzak)", "Narsalar va kitoblarni solib yuradigan buyum.", "general"),
    ("Hamyon (Koshelyok)", "Pul va bank kartalari solinadigan kichik buyum.", "general"),
    ("Pasport", "Inson shaxsini tasdiqlovchi asosiy hujjat.", "general"),

    # ================= MASHHUR FUTBOL KLUBLARI =================
    ("Real Madrid", "Ispaniyaning eng ko‘p Chempionlar ligasini yutgan qirollik futbol klubi.", "general"),
    ("Barselona", "Mashhur ispan futbol klubi («Barsa»).", "general"),
    ("Manchester Yunayted", "Angliyaning eng mashhur va titulli futbol klublaridan biri.", "general"),
    ("Manchester Siti", "Angliya futbolining yetakchi zamonaviy klublaridan biri.", "general"),
    ("Liverpul", "«You’ll Never Walk Alone» madhiyasi bilan mashhur ingliz klubi.", "general"),
    ("Bavariya (Bayern Munich)", "Germaniyaning eng mashhur va kuchli futbol klubi.", "general"),
    ("PSJ (Paris Saint-Germain)", "Fransiyaning eng mashhur futbol klublaridan biri.", "general"),
    ("Paxtakor", "O‘zbekistonning eng ko‘p chempion bo‘lgan mashhur futbol klubi.", "general"),

    # ================= 5. ENG MASHHUR SPORTCHILAR (FAQAT O'G'IL BOLALARGA) =================
    ("Lionel Messi", "Jahon chempioni bo‘lgan afsonaviy argentinalik futbolchi.", "sport"),
    ("Krishtianu Ronaldu", "Futbol tarixidagi eng ko‘p gol urgan mashhur futbolchi.", "sport"),
    ("Neymar", "Texnikasi va fintlari bilan mashhur braziliyalik futbolchi.", "sport"),
    ("Kilian Mbappe", "Tezligi va gollari bilan mashhur fransuz futbolchisi.", "sport"),
    ("Erling Xoland", "Sermahsul to‘purarligi bilan mashhur norvegiyalik futbolchi.", "sport"),
    ("Zinedin Zidan", "Afsonaviy fransuz futbolchisi va murabbiyi.", "sport"),
    ("Ronaldinyo", "Tabassumi va ajoyib fintlari bilan mashhur braziliyalik futbolchi.", "sport"),
    ("Pele", "Uch karra jahon chempioni bo‘lgan afsonaviy futbolchi.", "sport"),
    ("Diego Maradona", "Afsonaviy argentinalik futbolchi.", "sport"),
    ("Abduqodir Husanov", "Angliya Premyer ligasida o‘ynagan o‘zbekistonlik futbolchi.", "sport"),
    ("Eldor Shomurodov", "O‘zbekiston terma jamoasi hujumchisi.", "sport"),
    ("Maykl Jordan", "Basketbol tarixidagi eng buyuk o‘yinchi.", "sport"),
    ("LeBron Jeyms", "NBA tarixidagi eng mashhur basketbolchilardan biri.", "sport"),
    ("Muhammad Ali", "Boks tarixidagi eng mashhur afsonaviy bokschi.", "sport"),
    ("Mayk Tayson", "Eng mashhur og‘ir vaznli bokschilardan biri.", "sport"),
    ("Bahodir Jalolov", "Ikki karra Olimpiya chempioni bo‘lgan o‘zbekistonlik bokschi.", "sport"),
    ("Xabib Nurmagomedov", "Mag‘lubiyatsiz eng mashhur MMA chempioni.", "sport"),
    ("Konor Makgregor", "MMA olamidagi eng mashhur jangchilardan biri.", "sport"),
    ("Useyn Bolt", "Dunyoning eng tez yuguruvchi sprinteri.", "sport"),
    ("Nodirbek Abdusattorov", "Tezkor shaxmat bo‘yicha jahon chempioni bo‘lgan o‘zbek grossmeysteri.", "sport"),
]

# ================= FUTBOL OLAMI =================
FOOTBALL_ROLES: list[tuple[str, str, str]] = [
    ("Lionel Messi", "8 karra «Oltin to‘p» sohibi, jahon chempioni bo‘lgan afsonaviy futbolchi.", "sport"),
    ("Krishtianu Ronaldu", "Futbol tarixidagi eng ko‘p gol urgan mashhur futbolchi.", "sport"),
    ("Neymar", "Texnikasi va fintlari bilan mashhur braziliyalik futbolchi.", "sport"),
    ("Kilian Mbappe", "Tezligi va sermahsulligi bilan mashhur fransuz hujumchisi.", "sport"),
    ("Erling Xoland", "Norvegiyalik gol mashinasi, kuchli markaziy hujumchi.", "sport"),
    ("Karim Benzema", "«Oltin to‘p» sohibi bo‘lgan fransuz hujumchisi.", "sport"),
    ("Luka Modrich", "«Oltin to‘p» sohibi bo‘lgan xorvatiyalik yarimhimoyachi.", "sport"),
    ("Kevin De Bryuyne", "Ajoyib paslari bilan mashhur belgiyalik yarimhimoyachi.", "sport"),
    ("Muhammad Saloh", "Misrlik tezkor va sermahsul vinger.", "sport"),
    ("Vinisius Junior", "Braziliyalik tezkor va texnik vinger.", "sport"),
    ("Jud Bellingem", "Angliyalik yulduz yarimhimoyachi.", "sport"),
    ("Lamin Yamal", "Ispaniyalik yosh vunderkind vinger.", "sport"),
    ("Pedri", "Ispaniyalik ijodkor yarimhimoyachi.", "sport"),
    ("Gavi", "Jangovar ispaniyalik yarimhimoyachi.", "sport"),
    ("Rodri", "«Oltin to‘p» sohibi bo‘lgan ispaniyalik tayanch yarimhimoyachi.", "sport"),
    ("Bukayo Saka", "Angliyalik chapaqay vinger.", "sport"),
    ("Fil Foden", "Angliyalik texnik yarimhimoyachi va vinger.", "sport"),
    ("Harri Keyn", "Angliya terma jamoasi va «Bavariya» to‘purari.", "sport"),
    ("Robert Levandovski", "Polshalik sermahsul markaziy hujumchi.", "sport"),
    ("Antuan Grizmann", "Fransuz hujumkor yarimhimoyachisi va hujumchi.", "sport"),
    ("Zinedin Zidan", "Jahon chempioni va Chempionlar ligasi afsonasi.", "sport"),
    ("Ronaldinyo", "Tabassumi va fintlari bilan futbolni sevdirgan braziliyalik afsona.", "sport"),
    ("Ronaldo Nazario", "«So‘yloq» lakabli afsonaviy braziliyalik hujumchi.", "sport"),
    ("Pele", "Uch karra jahon chempioni bo‘lgan futbol qiroli.", "sport"),
    ("Diego Maradona", "Afsonaviy argentinalik futbolchi.", "sport"),
    ("Johan Kroyff", "Total futbol g‘oyasining ramzi bo‘lgan niderlandiyalik afsona.", "sport"),
    ("Andres Inesta", "2010-yilgi JCh finalidagi oltin gol muallifi, ispaniyalik afsona.", "sport"),
    ("Xavi Ernandes", "Tiki-taka davrining buyuk dirijyori.", "sport"),
    ("Serxio Buskets", "Mashhur ispaniyalik tayanch yarimhimoyachi.", "sport"),
    ("Karles Puyol", "«Barselona»ning sadoqatli va jasur sardori.", "sport"),
    ("Jerar Pike", "Ispaniyalik markaziy himoyachi.", "sport"),
    ("Serxio Ramos", "Mashhur ispaniyalik markaziy himoyachi va sardor.", "sport"),
    ("Marselo", "Braziliyalik hujumkor chap qanot himoyachisi.", "sport"),
    ("Dani Karvaxal", "Ispaniyalik tajribali o‘ng qanot himoyachisi.", "sport"),
    ("Toni Kroos", "Aniqlik ustasi bo‘lgan nemis yarimhimoyachisi.", "sport"),
    ("Mesut O‘zil", "Ajoyib paslari bilan tanilgan nemis yarimhimoyachisi.", "sport"),
    ("Tomas Myuller", "«Bavariya» va Germaniya termasining tajribali hujumkor o‘yinchisi.", "sport"),
    ("Manuel Noyer", "Sweeper-keeper uslubini yaratgan afsonaviy darvozabon.", "sport"),
    ("Iker Kasilyas", "Jahon va Yevropa chempioni bo‘lgan ispaniyalik darvozabon.", "sport"),
    ("Janluidji Buffon", "Italiyalik afsonaviy darvozabon.", "sport"),
    ("Tibo Kurtua", "Belgiyalik baland bo‘yli darvozabon.", "sport"),
    ("Alisson Bekker", "Braziliyalik mahoratli darvozabon.", "sport"),
    ("Ederson", "Oyoqda ajoyib o‘ynaydigan braziliyalik darvozabon.", "sport"),
    ("Emiliano Martines", "Argentina bilan jahon chempioni bo‘lgan darvozabon.", "sport"),
    ("David De Xea", "Ispaniyalik mashhur darvozabon.", "sport"),
    ("Petr Chex", "Shlem bilan o‘ynagan mashhur chexiyalik darvozabon.", "sport"),
    ("Oliver Kan", "Nemis futbolining afsonaviy darvozaboni.", "sport"),
    ("Lev Yashin", "«Oltin to‘p» yutgan yagona darvozabon.", "sport"),
    ("Kaka", "2007-yilgi «Oltin to‘p» sohibi bo‘lgan braziliyalik futbolchi.", "sport"),
    ("Rivaldo", "Braziliyalik chapaqay yulduz futbolchi.", "sport"),
    ("Romario", "1000 dan ortiq gol urganini aytgan braziliyalik hujumchi.", "sport"),
    ("Roberto Karlos", "Kuchli jarima zarbalari bilan mashhur braziliyalik himoyachi.", "sport"),
    ("Kafu", "Ikki karra jahon chempioni bo‘lgan braziliyalik o‘ng qanot himoyachisi.", "sport"),
    ("Paolo Maldini", "«Milan» va Italiya termasining buyuk himoyachisi.", "sport"),
    ("Alessandro Nesta", "Italiyalik klassik markaziy himoyachi.", "sport"),
    ("Fabio Kannavaro", "Himoyachi bo‘la turib «Oltin to‘p» yutgan italiyalik.", "sport"),
    ("Andrea Pirlo", "Italiyalik maydon dirijyori, jarima zarbalari ustasi.", "sport"),
    ("Franchesko Totti", "«Roma»ning umrbod sodiq afsonasi.", "sport"),
    ("Alessandro Del Pyero", "«Yuventus»ning afsonaviy hujumchisi.", "sport"),
    ("Roberto Badjo", "Italiyalik mashhur futbolchi.", "sport"),
    ("Jorj Vea", "«Oltin to‘p» yutgan liberiyalik futbolchi.", "sport"),
    ("Didye Drogba", "«Chelsi» va Kot-d’Ivuar afsonasi.", "sport"),
    ("Samuel Eto’O", "Kamerunlik mashhur hujumchi.", "sport"),
    ("Sadio Mane", "Senegallik tezkor vinger.", "sport"),
    ("Riyad Mahrez", "Jazoirlik texnik vinger.", "sport"),
    ("Ashraf Hakimi", "Marokashlik tezkor o‘ng qanot himoyachisi.", "sport"),
    ("Ngolo Kante", "Charchamaydigan fransiyalik tayanch yarimhimoyachi.", "sport"),
    ("Pol Pogba", "Fransiyalik mashhur yarimhimoyachi.", "sport"),
    ("Tyerri Anri", "«Arsenal» va Fransiya termasining afsonaviy hujumchisi.", "sport"),
    ("Patrik Vieyra", "Fransiyalik sobiq yarimhimoyachi.", "sport"),
    ("Frank Riberi", "Fransiyalik tezkor va texnik vinger.", "sport"),
    ("Aryen Robben", "O‘ng qanotdan markazga kirib zarba berishi bilan mashhur niderlandiyalik.", "sport"),
    ("Robin van Persi", "Niderlandiyalik mashhur hujumchi.", "sport"),
    ("Dennis Bergkamp", "Niderlandiyalik texnik hujumchi.", "sport"),
    ("Ruud Gullit", "Niderlandiyalik afsonaviy futbolchi.", "sport"),
    ("Marko van Basten", "Uch karra «Oltin to‘p» sohibi bo‘lgan niderlandiyalik hujumchi.", "sport"),
    ("Virdjil van Deyk", "Niderlandiyalik kuchli markaziy himoyachi.", "sport"),
    ("Frenki de Yong", "Niderlandiyalik yarimhimoyachi.", "sport"),
    ("Devid Bekhem", "Jarima zarbalari va uzatmalari bilan mashhur ingliz futbolchisi.", "sport"),
    ("Ueyn Runi", "«Manchester Yunayted» va Angliya termasi to‘purari.", "sport"),
    ("Stiven Jerrard", "«Liverpul»ning afsonaviy sardori.", "sport"),
    ("Frenk Lempard", "«Chelsi»ning eng sermahsul yarimhimoyachilaridan biri.", "sport"),
    ("Pol Skoulz", "«Manchester Yunayted»ning mashhur yarimhimoyachisi.", "sport"),
    ("Rayn Giggz", "«Manchester Yunayted» safida eng ko‘p o‘yin o‘tkazgan futbolchi.", "sport"),
    ("Rio Ferdinand", "Angliyalik mashhur markaziy himoyachi.", "sport"),
    ("Jon Terri", "«Chelsi»ning sobiq sardori va markaziy himoyachisi.", "sport"),
    ("Garet Beyl", "Uelslik tezkor vinger, final gollari muallifi.", "sport"),
    ("Luka Suarres / Luis Suares", "Urugvaylik sermahsul hujumchi.", "sport"),
    ("Edinson Kavani", "Urugvaylik hujumchi.", "sport"),
    ("Xames Rodriges", "Kolumbiyalik chapaqay yarimhimoyachi.", "sport"),
    ("Radamel Falkao", "Kolumbiyalik hujumchi.", "sport"),
    ("Anxel Di Mariya", "Argentinalik tajribali vinger.", "sport"),
    ("Serxio Aguero", "«Manchester Siti» afsonaviy to‘purari.", "sport"),
    ("Gonsalo Iguain", "Argentinalik hujumchi.", "sport"),
    ("Paulo Dibala", "Argentinalik chapaqay hujumkor futbolchi.", "sport"),
    ("Lautaro Martines", "Argentinalik hujumchi.", "sport"),
    ("Xulian Alvares", "Jahon chempioni bo‘lgan argentinalik hujumchi.", "sport"),
    ("Koul Palmer", "Angliyalik yosh yulduz yarimhimoyachi.", "sport"),
    ("Martin Edegor", "Norvegiyalik sardor va pleymeyker.", "sport"),
    ("Deklan Rays", "Angliyalik tayanch yarimhimoyachi.", "sport"),
    ("Bernardu Silva", "Portugaliyalik texnik yarimhimoyachi.", "sport"),
    ("Brunu Fernandesh", "Portugaliyalik kreativ yarimhimoyachi.", "sport"),
    ("Rafael Leau", "Portugaliyalik tezkor vinger.", "sport"),
    ("Joau Feliks", "Portugaliyalik hujumkor futbolchi.", "sport"),
    ("Pepe", "Portugaliyalik tajribali va qattiqqo‘l himoyachi.", "sport"),
    ("Ruben Diash", "Portugaliyalik markaziy himoyachi.", "sport"),
    ("Son Xyon Min", "Janubiy koreyalik tezkor vinger.", "sport"),
    ("Park Ji Sun", "Janubiy koreyalik sobiq futbolchi.", "sport"),
    ("Keisuke Honda", "Yaponiyalik mashhur futbolchi.", "sport"),
    ("Takumi Minamino", "Yaponiyalik futbolchi.", "sport"),
    ("Abduqodir Husanov", "Angliya Premyer ligasida o‘ynagan o‘zbekistonlik himoyachi.", "sport"),
    ("Eldor Shomurodov", "O‘zbekiston terma jamoasi hujumchisi.", "sport"),
    ("Jaloliddin Masharipov", "O‘zbekistonlik texnik vinger.", "sport"),
    ("Abbosbek Fayzullayev", "O‘zbekistonlik iqtidorli yarimhimoyachi.", "sport"),
    ("Otabek Shukurov", "O‘zbekistonlik markaziy yarimhimoyachi.", "sport"),
    ("Odil Ahmedov", "O‘zbek futbolining eng taniqli yarimhimoyachilaridan biri.", "sport"),
    ("Maksim Shatskix", "O‘zbekistonlik mashhur sobiq hujumchi.", "sport"),
    ("Server Jeparov", "Ikki karra Osiyoning eng yaxshi futbolchisi bo‘lgan o‘zbekistonlik.", "sport"),
    ("Mirjalol Qosimov", "O‘zbek futbolining afsonasi, jarima zarbalari ustasi.", "sport"),
    ("Igor Sergeyev", "O‘zbekistonlik hujumchi.", "sport"),
    ("Husniddin Aliqulov", "O‘zbekistonlik markaziy himoyachi.", "sport"),
    ("O‘tkir Yusupov", "O‘zbekiston terma jamoasi darvozaboni.", "sport"),
    ("Zlatan Ibrahimovich", "Shvetsiyalik xarizmatik va sermahsul hujumchi.", "sport"),
    ("Erling / Xvicha Kvaratsxeliya", "Gruziyalik texnik vinger.", "sport"),
    ("Victor Osimhen", "Nigeriyalik kuchli markaziy hujumchi.", "sport"),
    ("Mousa / Mohamed Kudus", "Ganali futbolchi.", "sport"),
    ("Christian Pulisic", "Amerikalik vinger.", "sport"),
    ("Achraf / Hakim Ziyesh", "Marokashlik chapaqay vinger.", "sport"),
    ("Yassine Bounou (Bono)", "Marokashlik mahoratli darvozabon.", "sport"),
    ("Kalidu Kulibali", "Senegallik markaziy himoyachi.", "sport"),
    ("Antonio Ryudiger", "Germaniyalik tezkor va qattiqqo‘l markaziy himoyachi.", "sport"),
    ("Joshua Kimmix", "Germaniyalik universal futbolchi.", "sport"),
    ("Ilkay Gyundogan", "Germaniyalik tajribali yarimhimoyachi.", "sport"),
    ("Florian Virts", "Germaniyalik yosh yulduz yarimhimoyachi.", "sport"),
    ("Jamal Musiala", "Germaniyalik texnik hujumkor yarimhimoyachi.", "sport"),
    ("Kai Xaverts", "Germaniyalik hujumkor o‘yinchi.", "sport"),
    ("Timo Verner", "Germaniyalik tezkor hujumchi.", "sport"),
    ("Mario Gotse", "2014-yilgi JCh finali goli muallifi, nemis futbolchisi.", "sport"),
    ("Bastyan Shvaynshtayger", "2014-yilgi jahon chempioni bo‘lgan nemis yarimhimoyachisi.", "sport"),
    ("Filip Lam", "Nemis futbolining afsonaviy qanot himoyachisi va sardori.", "sport"),
    ("Miroslav Kloze", "Jahon chempionatlari tarixidagi eng ko‘p gol urgan futbolchi.", "sport"),
    ("Lukas Podolski", "Kuchli chap oyoq zarbasiga ega nemis futbolchisi.", "sport"),
    ("Fernando Torres", "Ispaniyalik mashhur hujumchi.", "sport"),
    ("David Vilya", "Ispaniya termasi tarixidagi eng yaxshi to‘purarlardan biri.", "sport"),
    ("Xabi Alonso", "Ispaniyalik sobiq yarimhimoyachi va murabbiy.", "sport"),
    ("Dani Olmo", "Ispaniyalik hujumkor yarimhimoyachi.", "sport"),
    ("Niko Uilyams", "Ispaniyalik tezkor vinger.", "sport"),
    ("Alvaro Morata", "Ispaniyalik hujumchi.", "sport"),
    ("Jordi Alba", "Ispaniyalik tezkor chap qanot himoyachisi.", "sport"),
    ("Kylian / Ousmane Dembele", "Fransiyalik ikki oyoqda ham o‘ynay oladigan vinger.", "sport"),
    ("Aurelien Tchuameni", "Fransiyalik tayanch yarimhimoyachi.", "sport"),
    ("Eduardo Kamavinga", "Fransiyalik yosh yarimhimoyachi.", "sport"),
    ("Teo Ernandes", "Fransiyalik tezkor chap qanot himoyachisi.", "sport"),
    ("Dayot Upamekano", "Fransiyalik markaziy himoyachi.", "sport"),
    ("Rafael Varan", "To‘rt karra Chempionlar ligasi g‘olibi bo‘lgan fransiyalik himoyachi.", "sport"),
    ("Karim / Olivier Jiru", "Fransiyalik tajribali hujumchi.", "sport"),
    ("Hugo Lloris", "Fransiyalik sobiq sardor va darvozabon.", "sport"),
    ("Kasemiro", "Braziliyalik tajribali tayanch yarimhimoyachi.", "sport"),
    ("Real Madrid", "Ispaniyaning eng ko‘p Chempionlar ligasini yutgan qirollik klubi.", "general"),
    ("Barselona", "Mashhur ispan futbol klubi («Barsa»).", "general"),
    ("Atletiko Madrid", "Madridning jangovar ispan klubi.", "general"),
    ("Manchester Yunayted", "Angliyaning eng mashhur va titulli klublaridan biri.", "general"),
    ("Manchester Siti", "Angliya futbolining zamonaviy grand klubi.", "general"),
    ("Liverpul", "«You’ll Never Walk Alone» madhiyasi bilan mashhur ingliz klubi.", "general"),
    ("Arsenal", "Londonning mashhur ingliz futbol klubi.", "general"),
    ("Chelsi", "Londonning ko‘k rangli mashhur klubi.", "general"),
    ("Tottenhem", "Shimoliy Londonning mashhur ingliz klubi.", "general"),
    ("Nyukasl Yunayted", "Angliyaning tarixiy klublaridan biri.", "general"),
    ("Bavariya (Bayern Munich)", "Germaniyaning eng mashhur va ko‘p sovrinli klubi.", "general"),
    ("Borussiya Dortmund", "Sariq-qora rangli mashhur nemis klubi.", "general"),
    ("Bayer Leverkuzen", "Germaniyaning mashhur futbol klubi.", "general"),
    ("RB Leypsig", "Germaniyaning zamonaviy klublaridan biri.", "general"),
    ("Yuventus", "«Keksa sinyora» nomi bilan tanilgan italyan klubi.", "general"),
    ("Inter Milan", "Milanning «Neradzurri» futbol klubi.", "general"),
    ("AC Milan", "Yevropada eng ko‘p sovrin yutgan italyan klublaridan biri.", "general"),
    ("Napoli", "Neapol shahrining mashhur italyan klubi.", "general"),
    ("Roma", "Rimning mashhur italyan futbol klubi.", "general"),
    ("PSJ (Paris Saint-Germain)", "Fransiyaning eng mashhur futbol klubi.", "general"),
    ("Marsel", "Fransiyaning tarixiy futbol klubi.", "general"),
    ("Monako", "Fransiya chempionatining mashhur klubi.", "general"),
    ("Ayaks", "Niderlandiyaning yosh iqtidorlarni tarbiyalovchi afsonaviy klubi.", "general"),
    ("PSV Eyndxoven", "Niderlandiyaning mashhur futbol klubi.", "general"),
    ("Portu", "Portugaliyaning eng kuchli klublaridan biri.", "general"),
    ("Benfika", "Portugaliyaning mashhur futbol klubi.", "general"),
    ("Sporting Lissabon", "Portugaliyaning taniqli klubi.", "general"),
    ("Seltik", "Shotlandiyaning eng mashhur futbol klubi.", "general"),
    ("Reynjers", "Shotlandiyaning mashhur futbol klubi.", "general"),
    ("Galatasaroy", "Turkiyaning eng mashhur futbol klublaridan biri.", "general"),
    ("Fenerbahche", "Istanbulning mashhur turk klubi.", "general"),
    ("Beshiktosh", "Turkiyaning taniqli futbol klubi.", "general"),
    ("Al-Hilol", "Saudiya Arabistonining eng mashhur klublaridan biri.", "general"),
    ("Al-Nassr", "Saudiya Arabistonining taniqli futbol klubi.", "general"),
    ("Inter Mayami", "AQSh MLS ligasidagi mashhur klub.", "general"),
    ("Paxtakor", "O‘zbekistonning eng ko‘p chempion bo‘lgan mashhur futbol klubi.", "general"),
    ("Nasaf", "Qarshining mashhur o‘zbek futbol klubi.", "general"),
    ("Neftchi", "Farg‘onaning tarixiy o‘zbek futbol klubi.", "general"),
    ("Bunyodkor", "Toshkentning mashhur o‘zbek futbol klubi.", "general"),
    ("Pep Gvardiola", "Taktik yangiliklari va ko‘p sovrinlari bilan mashhur ispaniyalik murabbiy.", "sport"),
    ("Karlo Anchelotti", "Chempionlar ligasini eng ko‘p yutgan afsonaviy murabbiylardan biri.", "sport"),
    ("Joze Mourinyo", "«Special One» lakabli mashhur portugaliyalik murabbiy.", "sport"),
    ("Yurgen Klopp", "«Heavy metal» futboli va emotsiyalari bilan tanilgan nemis murabbiyi.", "sport"),
    ("Ser Aleks Fergyuson", "«Manchester Yunayted»ni 26 yil boshqargan afsonaviy shotlandiyalik murabbiy.", "sport"),
    ("Arsen Venger", "«Arsenal»ni uzoq yillar boshqargan fransiyalik murabbiy.", "sport"),
    ("Xavi Ernandes", "«Barselona»ning sobiq bosh murabbiyi.", "sport"),
    ("Xansi Flik", "Germaniyalik mashhur futbol murabbiyi.", "sport"),
    ("Luis Enrike", "Ispaniyalik mashhur murabbiy.", "sport"),
    ("Diego Simeone", "«Atletiko Madrid»ning hissiyotli argentinalik murabbiyi.", "sport"),
    ("Zinedin Zidan", "Ketma-ket 3 marta Chempionlar ligasini yutgan murabbiy.", "sport"),
    ("Tomas Tuxel", "Germaniyalik mashhur futbol murabbiyi.", "sport"),
    ("Antonio Konte", "Italiyalik talabchan va sovrindor murabbiy.", "sport"),
    ("Massimiliano Allegri", "Italiyalik tajribali murabbiy.", "sport"),
    ("Simo­ne Indzagi", "Italiyalik mashhur futbol murabbiyi.", "sport"),
    ("Xabi Alonso", "Ispaniyalik yosh va muvaffaqiyatli murabbiy.", "sport"),
    ("Unai Emeri", "Yevropa ligasi rekordchisi bo‘lgan ispaniyalik murabbiy.", "sport"),
    ("Mikel Arteta", "«Arsenal» bosh murabbiyi.", "sport"),
    ("Lionel Skaloni", "Argentina bilan Jahon chempionati va Kopa Amerikani yutgan murabbiy.", "sport"),
    ("Didye Desham", "Futbolchi va murabbiy sifatida jahon chempioni bo‘lgan fransiyalik.", "sport"),
    ("Garet Sautgeyt", "Angliya terma jamoasining sobiq bosh murabbiyi.", "sport"),
    ("Luis de la Fuente", "Yevropa chempioni bo‘lgan ispaniyalik murabbiy.", "sport"),
    ("Yulian Nagelsmann", "Germaniyalik zamonaviy murabbiy.", "sport"),
    ("Maurisio Pochettino", "Argentinalik mashhur futbol murabbiyi.", "sport"),
    ("Marselo Byelsa", "Argentinalik tajribali va o‘ziga xos murabbiy.", "sport"),
    ("Yoxakim Lyov", "2014-yilgi jahon chempioni bo‘lgan nemis murabbiyi.", "sport"),
    ("Visente del Boske", "Jahon va Yevropa chempioni bo‘lgan ispaniyalik murabbiy.", "sport"),
    ("Fabio Kapello", "Italiyalik tajribali murabbiy.", "sport"),
    ("Srechko Katanets", "O‘zbekiston milliy terma jamoasining sobiq bosh murabbiyi.", "sport"),
]

# ================= MULTIK QAHRAMONLAR =================
CARTOON_ROLES: list[tuple[str, str, str]] = [
    ("Po", "«Kung Fu Panda» multfilmidagi kung-fu ustasi bo‘lgan quvnoq panda.", "general"),
    ("Tay Lung", "Usta Shifuning sobiq shogirdi, qamoqdan qochgan qudratli qor qoploni.", "general"),
    ("Lord Shen", "To‘p qurollari yaratgan ayyor oq tovus («Kung Fu Panda 2» yovuzi).", "general"),
    ("General Kay", "Ruhlar olamidan qaytgan yashil ko‘zli yovuz ho‘kiz («Kung Fu Panda 3»).", "general"),
    ("Usta Shifu", "Poni kung-fuga o‘rgatgan qattiqqo‘l, ammo mehribon ustoz.", "general"),
    ("Usta Oogway", "«Kung Fu Panda»dagi donishmand keksa toshbaqa.", "general"),
    ("Tigress", "Beshlikning eng kuchli va jiddiy a’zosi bo‘lgan yo‘lbars.", "general"),
    ("Mantis", "Kichkina, ammo chaqqon beshiktervatar («Kung Fu Panda» qahramoni).", "general"),
    ("Monkey", "Quvnoq va chaqqon maymun («Kung Fu Panda» qahramoni).", "general"),
    ("Crane", "«Kung Fu Panda»dagi turna qahramoni.", "general"),
    ("Viper", "«Kung Fu Panda»dagi ilon qahramoni.", "general"),
    ("Shrek", "Botqoqda yashovchi yashil ulkan mahluq (multfilm qahramoni).", "general"),
    ("Eshak (Donkey)", "Shrekning sergap va kulgili sadoqatli do‘sti.", "general"),
    ("Etikli Mushuk (Puss in Boots)", "Qilichboz, jasur va ayyor mushuk.", "general"),
    ("Fiona", "Shrekning rafiqasi, kunduzi malika, kechasi yashil mahluq.", "general"),
    ("Ajdaho", "«Shrek» multfilmidagi ulkan va olov purkaydigan ajdaho.", "general"),
    ("Sid", "«Muzlik davri» multfilmidagi gapdon va kulgili dangasa jonivor.", "general"),
    ("Manni", "«Muzlik davri»dagi mehribon va kuchli mamont.", "general"),
    ("Diego", "«Muzlik davri»dagi qilichtish yo‘lbars.", "general"),
    ("Skrat", "Doim yong‘oq ortidan quvib yuradigan qilichtish olmaxon.", "general"),
    ("Shkiper", "«Madagaskar» pingvinlarining qat’iyatli va aqlli sardori.", "general"),
    ("Kovalski", "«Madagaskar» pingvinlarining ixrochi va tahlilchi a’zosi.", "general"),
    ("Riko", "«Madagaskar» pingvinlarining portlovchi va jangovar a’zosi.", "general"),
    ("Prapor", "«Madagaskar» pingvinlarining eng kichik, mehribon va quvnoq a’zosi.", "general"),
    ("Elsa", "Muz va qor kuchiga ega malika («Frozen» multfilmidan).", "general"),
    ("Anna", "Elzaning quvnoq, sadoqatli va jasur singlisi («Frozen»).", "general"),
    ("Olaf", "«Frozen» multfilmidagi quvnoq qor odam.", "general"),
    ("Rapunzel", "Juda uzun tillarang sochli multfilm malikasi («Tangled»).", "general"),
    ("Flynn Rider", "Rapunzelga hamroh bo‘lgan quvnoq sarguzashtchi yigit.", "general"),
    ("Simba", "«The Lion King» multfilmidagi sher podshoh.", "general"),
    ("Timon", "«Hakuna Matata» shiori bilan yashovchi quvnoq merkat.", "general"),
    ("Pumbaa", "Timonning eng yaqin do‘sti bo‘lgan quvnoq to‘ng‘izcha.", "general"),
    ("Nemo", "Okeanda yo‘qolib qolgan kichkina baliqcha («Finding Nemo»).", "general"),
    ("Dori", "Xotirasi tez unutadigan, lekin juda mehribon ko‘k baliqcha.", "general"),
    ("Maugli", "Junglida o‘sgan inson bolasi («The Jungle Book»).", "general"),
    ("Balu", "Maugliga hayotni o‘rgatgan quvnoq va dangasa ayiq.", "general"),
    ("Bagira", "Mauglini himoya qiladigan aqlli qora pantera.", "general"),
    ("Sherkon", "Junglidagi yovuz va kuchli yo‘lbars («Maugli»).", "general"),
    ("Kaa", "Gipnoz qila oladigan ulkan ilon («Maugli»).", "general"),
    ("Papa Smurf", "Smurflar qishlog‘ining qizil qalpoqli donishmand rahbari.", "general"),
    ("Smurfetta", "Smurflar orasidagi mashhur qahramon.", "general"),
    ("Gargamel", "Smurflarni tutmoqchi bo‘ladigan kulgili va ayyor jodugar.", "general"),
    ("Azrael", "Gargamelning kulgili mushugi.", "general"),
    ("Chaqmoq Makvin (Cars)", "«Tachki» multfilmidagi 95-raqamli poygachi mashina.", "general"),
    ("Metr", "Makvinning sodiq va hazilkash evakuator do‘sti.", "general"),
    ("Sonik", "Yashin tezligida yuguradigan ko‘k tipratikan.", "general"),
    ("G‘azablangan qushlar (Angry Birds)", "Cho‘chqalarga qarshi kurashadigan mashhur qushlar qahramoni.", "general"),
    ("Minion", "Sariq, kichkina va kulgili multfilm jonzoti.", "general"),
    ("Gru", "Minionlarning xo‘jayini, sobiq yovuz qahramon.", "general"),
    ("Vektor", "«Yaxshi bo‘lish osonmi» multfilmidagi kulgili yovuz qahramon.", "general"),
    ("SpongeBob", "Dengiz ostida yashovchi sariq gubka.", "general"),
    ("Tom", "Jerrini tuta olmaydigan mashhur kulrang mushuk.", "general"),
    ("Jerry", "Tomni doim dog‘da qoldiradigan aqlli sichqoncha.", "general"),
    ("Mikki Maus", "Disney studiyasining eng mashhur sichqoncha qahramoni.", "general"),
    ("Donald Dak", "Tez jahli chiqadigan mashhur oq o‘rdak.", "general"),
    ("Tom (Talking Tom)", "Gapira oladigan mashhur kulrang mushuk qahramoni.", "general"),
    ("Pinokkio", "Yolg‘on gapirsa burni uzayadigan yog‘och bola.", "general"),
    ("Garfild", "Lazanyani yaxshi ko‘radigan dangasa sariq mushuk.", "general"),
]

# ================= KINO QAHRAMONLARI =================
MOVIE_CHARACTER_ROLES: list[tuple[str, str, str]] = [
    ("Temir odam (Iron Man / Tony Stark)", "Maxsus temir kostyumli milliarder ixtirochi superqahramon.", "general"),
    ("O‘rgimchak odam (Spider-Man)", "Devorlarga tirmashadigan va to‘r otadigan mashhur superqahramon.", "general"),
    ("Kapitan Amerika (Captain America)", "Qalqonli superaskar.", "general"),
    ("Tor (Thor)", "Molnir bolg‘asiga ega momaqaldiroq xudosi.", "general"),
    ("Hulk", "Jahli chiqqanda ulkan yashil maxluqqa aylanadigan qahramon.", "general"),
    ("Qora beva (Black Widow)", "Mohir josus va jangchi ayol superqahramon.", "general"),
    ("Doktor Strenj (Doctor Strange)", "Sehr va mistik kuchlarga ega superqahramon.", "general"),
    ("Qora pantera (Black Panther)", "Vakanda qiroli va superqahramon.", "general"),
    ("Chumoli odam (Ant-Man)", "Hajmini kichraytira oladigan superqahramon.", "general"),
    ("Yulduzli Lord (Star-Lord)", "Galaktika qo‘riqchilari yetakchisi.", "general"),
    ("Groot", "«I am Groot» deydigan daraxt qahramon.", "general"),
    ("Roket (Rocket Raccoon)", "Qurol-yarog‘ ustasi bo‘lgan yenot qahramon.", "general"),
    ("Loki", "Torning ukasi, ayyorlik va yolg‘on xudosi.", "general"),
    ("Thanos", "Cheksizlik toshlarini yig‘moqchi bo‘lgan ulkan yovuz qahramon.", "general"),
    ("Deadpool", "Hazilkash va o‘lmas anti-qahramon.", "general"),
    ("Rosomaxa (Wolverine)", "Adamantiy tirnoqlarga ega mashhur qahramon.", "general"),
    ("Venom", "O‘tkir tishli va qora simbiot bilan birlashgan qahramon.", "general"),
    ("Vanda Maksimoff / Qizil jodugar (Scarlet Witch)", "Kuchli sehr va telekinez qobiliyatiga ega qahramon.", "general"),
    ("Betmen (Batman)", "Ko‘rshapalak niqobli Gotem qahramoni.", "general"),
    ("Supermen (Superman)", "Ucha oladigan va lazer ko‘zli superqahramon.", "general"),
    ("Mo‘jizakor ayol (Wonder Woman)", "Kuchli va jasur superqahramon ayol.", "general"),
    ("Akvamen (Aquaman)", "Dengizlar hukmdori bo‘lgan superqahramon.", "general"),
    ("Flesh (The Flash)", "Yashin tezligida yugura oladigan superqahramon.", "general"),
    ("Joker", "Batmanning eng mashhur kulgili va xavfli dushmani.", "general"),
    ("Garri Potter (Harry Potter)", "Peshonasida chaqmoq chandig‘i bor yosh sehrgar.", "general"),
    ("Germiona Greynjer (Hermione Granger)", "Xogvartsning eng bilimdon va aqlli o‘quvchisi.", "general"),
    ("Ron Uizli (Ron Weasley)", "Garri Potterning eng yaqin do‘sti.", "general"),
    ("Albus Dambldor", "Xogvartsning donishmand direktori.", "general"),
    ("Severus Snegg (Snape)", "Xogvartsning sirli va kuchli sehrgar o‘qituvchisi.", "general"),
    ("Lord Voldemort", "Garri Potterning asosiy yovuz dushmani.", "general"),
    ("Hagrid", "Xogvartsning ulkan va mehribon o‘rmon qo‘riqchisi.", "general"),
    ("Drako Malfoy", "Garri Potterning Xogvartsdagi raqibi.", "general"),
    ("Jek Vorobyov (Jack Sparrow)", "«Karib dengizi qaroqchilari»dagi mashhur kapitan.", "general"),
    ("Terminator (T-800)", "Kelajakdan kelgan temir robot qahramon.", "general"),
    ("Indiana Jons", "Qadimiy xazinalar izlovchi arxeolog va sarguzashtchi.", "general"),
    ("Jeyms Bond (007)", "Eng mashhur maxfiy agent.", "general"),
    ("Qirol Artur", "Ekskalibur qilichi va Davra stoli ritsarlari afsonaviy qiroli.", "general"),
    ("Merlin", "Buyuk afsonaviy sehrgar, Qirol Arturning ustozi.", "general"),
    ("Jon Uik (John Wick)", "Mashhur jangari film qahramoni.", "general"),
    ("Dominik Toretto (Forsaj)", "«Oila»ni hamma narsadan ustun qo‘yuvchi poygachi qahramon.", "general"),
    ("Optimus Praym (Transformerlar)", "Avtobotlarning adolatli va ulkan robot sardori.", "general"),
    ("Bamblbi (Bumblebee — Transformerlar)", "Do‘stona va tezkor sariq avtobot.", "general"),
    ("King Kong", "Afsonaviy ulkan gorilla.", "general"),
    ("Godzilla", "Okeandagi afsonaviy ulkan maxluq.", "general"),
    ("Sherlok Xolms", "Mantiq va kuzatuv bilan sirlarni ochuvchi mashhur izquvar.", "general"),
    ("Villi Vonka", "Sehrli shokolad fabrikasi egasi.", "general"),
    ("Kruella (Cruella)", "O‘ziga xos uslub va moda ixlosmandi bo‘lgan mashhur qahramon.", "general"),
    ("Malefisenta", "Sehrli qora kuchga ega mashhur ertak yovuzi.", "general"),
    ("Peddington (Ayiqcha Peddington)", "Apelsin murabbosini yaxshi ko‘radigan muloyim ayiqcha.", "general"),
    ("Styuart Littl (Oq sichqoncha)", "Oilaga asrab olingan aqlli va jasur oq sichqoncha.", "general"),
    ("Avatar", "Pandora sayyorasi bilan bog‘liq mashhur kino qahramoni.", "general"),
    ("Robin Gud", "Boylarning boyligini olib kambag‘allarga ulashuvchi afsonaviy kamonchi.", "general"),
    ("Maksimus (Gladiator)", "Rim imperiyasining jasur sarkardasi va gladiator.", "general"),
    ("Brus Li (Kino qahramoni / Chen Chjen obrazi)", "Kino olamidagi afsonaviy jang san’ati qahramoni.", "general"),
    ("Tomas Shelbi", "«Peaky Blinders» serialidagi aqlli va qat’iyatli qahramon.", "general"),
    ("Po‘lat Alemdar", "«Qashqirlar makoni» serialining bosh qahramoni.", "general"),
    ("Sulton Sulaymon", "Usmonli imperiyasining mashhur sultoni (serial/tarix).", "general"),
    ("Xurram Sulton", "Usmonli imperiyasining mashhur malikasi.", "general"),
    ("Ibrohim Posho (Muhtasham yuz yil)", "«Muhtasham yuz yil» serialidagi bosh vazir va qahramon.", "general"),
    ("Sumbul og‘a", "«Muhtasham yuz yil» serialidagi saroy xodimi, kulgili obraz.", "general"),
    ("Mister Bin", "Kamgap, ammo kulgili vaziyatlarga tushadigan komik qahramon.", "general"),
    ("Kevin Makkallister", "Uyda yolg‘iz qolib o‘g‘rilarga tuzoq qo‘ygan bolakay.", "general"),
    ("Shurik (Kavkaz asirasi / Operatsiya Y)", "Ko‘zoynakli, sodda va topqir talaba qahramon.", "general"),
    ("Shum bola (Qoravoy)", "Sho‘x va sarguzashtsevar o‘zbek kino qahramoni.", "general"),
    ("Ivan Vasilyevich", "«Ivan Vasilyevich kasbini o‘zgartiradi» filmidagi mashhur obraz.", "general"),
    ("Charli Chaplin (Daydi)", "Ovozsiz kino davrining afsonaviy «Daydi» obrazi.", "general"),
    ("Kamol Soydere", "«Sevgi iztirobi» serialining bosh qahramoni.", "general"),
    ("Amir Kozcuoğlu", "«Sevgi iztirobi» serialidagi mashhur qahramon.", "general"),
    ("Nihan Sezin", "«Sevgi iztirobi» serialining bosh qahramonlaridan biri.", "general"),
]

# ================= AKTYORLAR =================
ACTOR_ROLES: list[tuple[str, str, str]] = [
    ("Jeki Chan", "Kulgili jangovar filmlar va o‘zi bajaradigan tryuklari bilan mashhur aktyor.", "general"),
    ("Dueyn Jonson (Skala)", "«Forsaj» va sarguzasht filmlar yulduzi bo‘lgan aktyor.", "general"),
    ("Jeyson Stetxem", "Jangari filmlari bilan mashhur britaniyalik aktyor.", "general"),
    ("Skott Edkins (Yuriy Boyka)", "Jangovar filmlar va Boyka roli bilan tanilgan aktyor.", "general"),
    ("Arnold Shvartsenegger", "Afsonaviy bodibilder va jangari filmlar aktyori.", "general"),
    ("Silvestr Stallone", "«Rokki» va «Rembo» filmlari yulduzi bo‘lgan aktyor.", "general"),
    ("Jan-Klod Van Damm", "Jang san’atlari filmlari bilan mashhur aktyor.", "general"),
    ("Tom Kruz", "«Uddalab bo‘lmas topshiriq» filmlari yulduzi bo‘lgan aktyor.", "general"),
    ("Leonardo Di Kaprio", "«Titanik» va ko‘plab mashhur filmlar yulduzi bo‘lgan aktyor.", "general"),
    ("Bred Pitt", "Mashhur amerikalik kino aktyori.", "general"),
    ("Uill Smit", "Mashhur amerikalik aktyor va ijodkor.", "general"),
    ("Jonni Depp", "Ko‘plab unutilmas rollari bilan tanilgan mashhur aktyor.", "general"),
    ("Kianu Rivz", "«Matritsa» va «Jon Uik» filmlari yulduzi bo‘lgan aktyor.", "general"),
    ("Jim Kerri", "Mimikasi va komediyalari bilan mashhur aktyor.", "general"),
    ("Rowan Atkinson", "Mister Bin rolini ijro etgan mashhur britaniyalik aktyor.", "general"),
    ("Morgan Friman", "Mashhur amerikalik kino aktyori.", "general"),
    ("Robert Dauni Jr.", "«Temir odam» va boshqa ko‘plab filmlar yulduzi bo‘lgan aktyor.", "general"),
    ("Kris Xemsvort", "Tor roli bilan mashhur avstraliyalik aktyor.", "general"),
    ("Tom Xolland", "Mashhur britaniyalik kino aktyori.", "general"),
    ("Zendaya", "Mashhur amerikalik aktrisa.", "general"),
    ("Anjelina Joli", "Mashhur amerikalik kino aktrisasi.", "general"),
    ("Skarlett Yoxansson", "Mashhur amerikalik kino aktrisasi.", "general"),
    ("Burak O‘zchivit", "Turk seriallari orqali juda mashhur bo‘lgan aktyor.", "general"),
    ("Nejati Shashmaz", "«Qashqirlar makoni» serialidagi roli bilan tanilgan aktyor.", "general"),
    ("Shohrux Xon", "Mashhur hind kino aktyori.", "general"),
    ("Amir Xon", "Mashhur hind kino aktyori.", "general"),
    ("Salmon Xon", "Mashhur hind kino aktyori.", "general"),
    ("Alisher Uzoqov", "Mashhur o‘zbek aktyori va rejissyori.", "general"),
    ("Ulug‘bek Qodirov", "O‘zbek kinosining eng taniqli aktyorlaridan biri.", "general"),
    ("Adiz Rajabov", "Mashhur o‘zbek kino va teatr aktyori.", "general"),
    ("Murod Rajabov", "O‘zbekiston xalq artisti, mashhur kino va teatr aktyori.", "general"),
    ("Neslihan Atagül", "«Sevgi iztirobi» seriali yulduzi bo‘lgan turk aktrisasi.", "general"),
    ("Kaan Urgancıoğlu", "«Sevgi iztirobi» va «Hukm» seriallari bilan tanilgan turk aktyori.", "general"),
    ("Meryem Uzerli", "«Muhtasham yuz yil» seriali bilan tanilgan aktrisa.", "general"),
    ("Kilian Merfi (Cillian Murphy)", "Mashhur irlandiyalik kino aktyori.", "general"),
    ("Kris Evans (Chris Evans)", "Mashhur amerikalik kino aktyori.", "general"),
    ("Mark Ruffalo", "Mashhur amerikalik kino aktyori.", "general"),
    ("Benedikt Kamberbetch", "Mashhur britaniyalik kino va teatr aktyori.", "general"),
    ("Deniel Redkliff", "Mashhur britaniyalik kino aktyori.", "general"),
    ("Emma Uotson", "Mashhur britaniyalik aktrisa.", "general"),
    ("Denzel Vashington", "Mashhur amerikalik kino aktyori.", "general"),
    ("Margo Robbi (Margot Robbie)", "Mashhur avstraliyalik aktrisa.", "general"),
    ("Gal Gadot", "Mashhur isroillik aktrisa.", "general"),
    ("Jennifer Lourens", "Mashhur amerikalik kino aktrisasi.", "general"),
    ("Anne Xeteuey", "Mashhur amerikalik kino aktrisasi.", "general"),
    ("Dilnoza Kubayeva", "Mashhur o‘zbek kino va teatr aktrisasi.", "general"),
    ("Kolin Morgan", "«Merlin» serialidagi bosh rol ijrochisi bo‘lgan aktyor.", "general"),
    ("Bredli Jeyms", "«Merlin» serialidagi Qirol Artur roli ijrochisi bo‘lgan aktyor.", "general"),
    ("Javohir Zokirov", "Mashhur o‘zbek kino va teatr aktyori.", "general"),
    ("Bobur Yo‘ldoshev", "Mashhur o‘zbek aktyori va rejissyori.", "general"),
    ("Farrux Soipov", "Mashhur o‘zbek kino aktyori.", "general"),
    ("Yulduz Rajabova", "Mashhur o‘zbek kino va teatr aktrisasi.", "general"),
    ("Ra’no Shodiyeva", "Mashhur o‘zbek kino va teatr aktrisasi.", "general"),
    ("Saida Rametova", "O‘zbekiston xalq artisti, mashhur aktrisa.", "general"),
    ("Halit Ergenç", "Mashhur turk kino va serial aktyori.", "general"),
    ("Elizabet Olsen", "Mashhur amerikalik kino aktrisasi.", "general"),
    ("Rayn Reynolds", "Mashhur kanadalik-amerikalik kino aktyori.", "general"),
]

# ================= O'ZBEKISTON OLAMI =================
UZBEK_ROLES: list[tuple[str, str, str]] = [
    ("Alisher Uzoqov", "Mashhur o‘zbek aktyori va rejissyori.", "general"),
    ("Ulug‘bek Qodirov", "O‘zbek kinosining eng taniqli aktyorlaridan biri.", "general"),
    ("Adiz Rajabov", "Mashhur o‘zbek kino va teatr aktyori.", "general"),
    ("Murod Rajabov", "O‘zbekiston xalq artisti, mashhur kino va teatr aktyori.", "general"),
    ("Javohir Zokirov", "Mashhur o‘zbek kino va teatr aktyori.", "general"),
    ("Bobur Yo‘ldoshev", "Mashhur o‘zbek aktyori va rejissyori.", "general"),
    ("Farrux Soipov", "Mashhur o‘zbek kino aktyori.", "general"),
    ("Dilnoza Kubayeva", "Mashhur o‘zbek kino va teatr aktrisasi.", "general"),
    ("Yulduz Rajabova", "Mashhur o‘zbek kino va teatr aktrisasi.", "general"),
    ("Ra’no Shodiyeva", "Mashhur o‘zbek kino va teatr aktrisasi.", "general"),
    ("Saida Rametova", "O‘zbekiston xalq artisti, mashhur aktrisa.", "general"),
    ("Matyoqub Matchonov", "Mashhur o‘zbek kino va teatr aktyori.", "general"),
    ("Muhammadiso Abdulhairov", "Mashhur o‘zbek kino va teatr aktyori.", "general"),
    ("Shukurullo Isroilov", "Mashhur o‘zbek qiziqchisi va aktyori.", "general"),
    ("Tolib Mo‘minov", "Mashhur o‘zbek aktyori va boshlovchisi.", "general"),
    ("Zarina Nizomiddinova", "Mashhur o‘zbek kino aktrisasi.", "general"),
    ("Hojiboy Tojiboyev", "Afsonaviy o‘zbek so‘z ustasi va qiziqchisi.", "general"),
    ("Avaz Oxun", "Mashhur o‘zbek qiziqchisi va so‘z ustasi.", "general"),
    ("Ma’ruf (Million jamoasi)", "«Million» jamoasining taniqli qiziqchi va aktyori.", "general"),
    ("Sherali Jo‘rayev", "Afsonaviy o‘zbek hofizi va qo‘shiqchisi («Karvon», «O‘zbegim»).", "general"),
    ("Yulduz Usmonova", "O‘zbekiston xalq artisti, eng mashhur estrada qo‘shiqchilaridan biri.", "general"),
    ("Ozodbek Nazarbekov", "Mashhur o‘zbek qo‘shiqchisi va san’at arbobi.", "general"),
    ("Shohruhxon", "Mashhur o‘zbek estrada qo‘shiqchisi va aktyori.", "general"),
    ("Ulug‘bek Rahmatullayev", "Ko‘plab xit qo‘shiqlar ijrochisi bo‘lgan mashhur xonanda.", "general"),
    ("Rayhon", "Mashhur o‘zbek estrada xonandasi.", "general"),
    ("Munisa Rizayeva", "Mashhur o‘zbek estrada qo‘shiqchisi.", "general"),
    ("Botir Qodirov", "Ta’sirli qo‘shiqlari bilan tanilgan o‘zbek xonandasi.", "general"),
    ("Hamdam Sobirov", "Zamonaviy o‘zbek xit qo‘shiqlarining mashhur ijrochisi.", "general"),
    ("Jaloliddin Ahmadaliyev", "Xalq orasida juda mashhur bo‘lgan o‘zbek qo‘shiqchisi.", "general"),
    ("Konsta", "Mashhur o‘zbek rep ijrochisi.", "general"),
    ("Shoxrux (Repper)", "O‘zbek rep olamining eng taniqli ijrochilaridan biri.", "general"),
    ("Sevara Nazarkhan", "Jahon sahnalarida ham tanilgan o‘zbek xonandasi.", "general"),
    ("Lola Yo‘ldosheva", "Mashhur o‘zbek xonandasi va aktrisasi.", "general"),
    ("Jahongir Poziljonov", "«Bojalar» guruhi asoschisi, xonanda va aktyor.", "general"),
    ("Abduqodir Husanov", "Angliya Premyer ligasida o‘ynagan o‘zbekistonlik futbolchi.", "sport"),
    ("Eldor Shomurodov", "O‘zbekiston terma jamoasi hujumchisi.", "sport"),
    ("Jaloliddin Masharipov", "O‘zbekistonlik texnik futbolchi.", "sport"),
    ("Abbosbek Fayzullayev", "O‘zbekistonlik iqtidorli futbolchi.", "sport"),
    ("Odil Ahmedov", "O‘zbek futbolining eng taniqli yarimhimoyachilaridan biri.", "sport"),
    ("Bahodir Jalolov", "Ikki karra Olimpiya chempioni bo‘lgan o‘zbekistonlik bokschi.", "sport"),
    ("Hasanboy Do‘smatov", "Ikki karra Olimpiya chempioni bo‘lgan o‘zbekistonlik bokschi.", "sport"),
    ("Nodirbek Abdusattorov", "Tezkor shaxmat bo‘yicha jahon chempioni bo‘lgan o‘zbek grossmeysteri.", "sport"),
    ("Javohir Sindarov", "Mashhur o‘zbek shaxmat grossmeysteri.", "sport"),
    ("Oksana Chusovitina", "Sakkizta Olimpiadada qatnashgan afsonaviy gimnastikachi.", "sport"),
    ("Diyora Keldiyorova", "Olimpiya chempioni bo‘lgan o‘zbekistonlik dzyudochi.", "sport"),
    ("Mittivine (Ulug‘bek Shokirov)", "Mashhur o‘zbek videoblogeri va ijodkori.", "general"),
    ("Liil Xurramov", "Mashhur o‘zbek blogeri va ijodkori.", "general"),
    ("Temur Alixonov", "Taniqli o‘zbek blogeri va ijodkori.", "general"),
    ("Shahlo Ahmedova", "Mashhur o‘zbek xonandasi, aktrisasi va blogeri.", "general"),
    ("Azimchik", "Taniqli o‘zbek videoblogeri va ijodkori.", "general"),
    ("Komol Qahhorov", "Mashhur o‘zbek blogeri va ijodkori.", "general"),
    ("Dili.me", "Taniqli o‘zbek blogeri va ijodkori.", "general"),
    ("Mirshakar Fayzulloyev", "Taniqli o‘zbek ijodkori va boshlovchisi.", "general"),
    ("Davron Kabulov", "Mashhur o‘zbek teleboshlovchisi, prodyuser va shoumen.", "general"),
    ("Sitora Farmonova", "Mashhur o‘zbek aktrisasi va boshlovchisi.", "general"),
    ("Bobur Mansurov", "Taniqli o‘zbek blogeri va ijodkori.", "general"),
    ("Alisher Navoiy", "Buyuk o‘zbek shoiri va mutafakkiri.", "general"),
    ("Zahiriddin Muhammad Bobur", "Shoir, sarkarda va Boburiylar saltanati asoschisi.", "general"),
    ("Abdulla Qodiriy", "O‘zbek romanchiligiga asos solgan buyuk yozuvchi.", "general"),
    ("Cho‘lpon", "Mashhur o‘zbek shoiri, yozuvchisi va dramaturgi.", "general"),
    ("G‘afur G‘ulom", "Xalqchil asarlari bilan mashhur o‘zbek shoiri va yozuvchisi.", "general"),
    ("Oybek", "«Qutlug‘ qon» va «Navoiy» romanlari muallifi, yozuvchi.", "general"),
    ("Abdulla Qahhor", "O‘zbek hikoyanavisligining yirik ustasi, yozuvchi.", "general"),
    ("Zulfiya", "Mashhur o‘zbek shoirasi.", "general"),
    ("Said Ahmad", "Mashhur o‘zbek yozuvchisi va hajviyot ustasi.", "general"),
    ("Erkin Vohidov", "O‘zbekiston Qahramoni, mashhur shoir.", "general"),
    ("Abdulla Oripov", "O‘zbekiston Qahramoni, O‘zbekiston xalq shoiri.", "general"),
    ("O‘tkir Hoshimov", "«Dunyoning ishlari» asari bilan mashhur o‘zbek yozuvchisi.", "general"),
    ("Muhammad Yusuf", "Xalq dilidagi misralari bilan tanilgan sevimli o‘zbek shoiri.", "general"),
    ("Xudoyberdi To‘xtaboyev", "Mashhur o‘zbek bolalar yozuvchisi.", "general"),
    ("Amir Temur", "Buyuk sarkarda va Sohibqiron.", "general"),
    ("Jaloliddin Manguberdi", "Xorazmning jasur hukmdori va sarkardasi.", "general"),
    ("Mirzo Ulug‘bek", "Buyuk astronom va olim.", "general"),
    ("Abu Ali ibn Sino", "Buyuk tabib va qomusiy olim.", "general"),
    ("Al-Xorazmiy", "Algebra faniga asos solgan buyuk olim.", "general"),
    ("Abu Rayhon Beruniy", "Buyuk qomusiy olim va mutafakkir.", "general"),
    ("Imom al-Buxoriy", "Buyuk muhaddis olim.", "general"),
    ("Ahmad al-Farg‘oniy", "Buyuk astronom olim.", "general"),
    ("Imom at-Termiziy", "Buyuk muhaddis olim.", "general"),
    ("To‘maris", "Massagetlarning jasur malikasi.", "general"),
    ("Shiroq", "Vatan uchun jonini fido qilgan afsonaviy cho‘pon qahramon.", "general"),
    ("Spitamen", "Qadimgi xalq qahramoni va sarkardasi.", "general"),
    ("Alpomish", "O‘zbek xalq og‘zaki ijodidagi afsonaviy alp qahramon.", "general"),
    ("Bibixonim", "Samarqanddagi ulkan tarixiy obida bilan bog‘liq mashhur siymo.", "general"),
    ("Nodirabegim", "Mashhur o‘zbek shoira va davlat arbobi.", "general"),
    ("Shum bola (Qoravoy)", "Sho‘x va sarguzashtsevar o‘zbek qahramoni.", "general"),
    ("Hoshimjon («Sariq devni minib»)", "«Sariq devni minib» asaridagi mashhur qahramon.", "general"),
]

# ================= MASHHUR SHAXSLAR =================
FAMOUS_PEOPLE_ROLES: list[tuple[str, str, str]] = [
    ("Amir Temur", "Buyuk sarkarda va Sohibqiron.", "general"),
    ("Chingizxon", "Mo‘g‘ul imperiyasi asoschisi.", "general"),
    ("Aleksandr Makedonskiy (Iskandar Zulqarnayn)", "Dunyoning katta qismini zabt etgan mashhur yunon sarkardasi.", "general"),
    ("Yuliy Sezar", "Qadimgi Rimning eng mashhur sarkardasi va hukmdori.", "general"),
    ("Napoleon Bonapart", "Mashhur fransuz imperatori va sarkardasi.", "general"),
    ("Kleopatra", "Qadimgi Misrning mashhur malikasi.", "general"),
    ("Avraam Linkoln", "AQShda qullikni bekor qilgan mashhur prezident.", "general"),
    ("Jorj Vashington", "AQShning birinchi prezidenti.", "general"),
    ("Mahatma Gandi", "Hindiston mustaqilligi uchun tinch yo‘l bilan kurashgan yetakchi.", "general"),
    ("Kristofor Kolumb", "Amerikani kashf etgan mashhur dengiz sayyohi.", "general"),
    ("Yuriy Gagarin", "Koinotga uchgan birinchi inson.", "general"),
    ("Nil Armstrong", "Oyga qadam qo‘ygan birinchi inson.", "general"),
    ("Sulton Sulaymon", "Usmonli imperiyasining mashhur sultoni.", "general"),
    ("Jaloliddin Manguberdi", "Xorazmning jasur hukmdori va sarkardasi.", "general"),
    ("Ivan Vasilyevich (Ivan IV Grozniy)", "Mashhur tarixiy hukmdor va kino obrazi.", "general"),
    ("Zahiriddin Muhammad Bobur", "Shoir, sarkarda va Boburiylar saltanati asoschisi.", "general"),
    ("Albert Eynshteyn", "Nisbiylik nazariyasini yaratgan mashhur fizik olim.", "general"),
    ("Isaak Nyuton", "Butun olam tortishish qonunini ochgan buyuk olim.", "general"),
    ("Nikola Tesla", "Elektr va radio sohasidagi mashhur ixtirochi.", "general"),
    ("Tomas Edison", "Elektr lampochkasi va ko‘plab ixtirolar muallifi.", "general"),
    ("Leonardo da Vinchi", "«Mona Liza»ni chizgan buyuk rassom va ixtirochi.", "general"),
    ("Arximed", "«Evrika!» deya mashhur bo‘lgan qadimgi yunon olimi.", "general"),
    ("Galileo Galiley", "Mashhur italyan astronomi va fizigi.", "general"),
    ("Mariya Kyuri", "Ikki karra Nobel mukofoti sohibi bo‘lgan mashhur olima.", "general"),
    ("Stiven Xoking", "Qora tuynuklar va koinot sirlarini o‘rgangan mashhur fizik.", "general"),
    ("Abu Ali ibn Sino", "Buyuk tabib va qomusiy olim.", "general"),
    ("Al-Xorazmiy", "Algebra faniga asos solgan buyuk olim.", "general"),
    ("Mirzo Ulug‘bek", "Buyuk astronom va matematik olim.", "general"),
    ("Uilyam Shekspir", "«Romeo va Julyetta», «Gamlet» asarlari muallifi, buyuk dramaturg.", "general"),
    ("Volfgang Amadey Motsart", "Buyuk avstriyalik bastakor.", "general"),
    ("Lyudvig van Betxoven", "Mashhur nemis bastakori.", "general"),
    ("Konfutsiy", "Qadimgi Xitoyning mashhur faylasufi va mutafakkiri.", "general"),
    ("Aristotel", "Buyuk yunon faylasufi, Iskandar Zulqarnaynning ustozi.", "general"),
    ("Aleksandr Pushkin", "Mashhur rus shoiri va yozuvchisi.", "general"),
    ("Lev Tolstoy", "«Urush va tinchlik», «Anna Karenina» romanlari muallifi.", "general"),
    ("Fyodor Dostoyevskiy", "«Jinoyat va jazo» muallifi, mashhur yozuvchi.", "general"),
    ("Alisher Navoiy", "Buyuk shoir va mutafakkir.", "general"),
    ("Alfred Nobel", "Dinamit ixtirochisi va Nobel mukofoti asoschisi.", "general"),
    ("Ilon Mask", "Tesla, SpaceX va X rahbari, mashhur milliarder.", "general"),
    ("Stiv Jobs", "Apple va iPhone yaratuvchisi.", "general"),
    ("Bill Geyts", "Microsoft asoschisi.", "general"),
    ("Mark Tsukerberg", "Facebook va Meta rahbari.", "general"),
    ("Pavel Durov", "Telegram messenjeri asoschisi.", "general"),
    ("Jeff Bezos", "Amazon asoschisi.", "general"),
    ("Maykl Jekson", "«Pop qiroli» deb tanilgan afsonaviy qo‘shiqchi.", "general"),
    ("Teylor Svift", "Zamonaviy dunyoning eng mashhur pop qo‘shiqchilaridan biri.", "general"),
    ("Shakira", "Mashhur kolumbiyalik qo‘shiqchi.", "general"),
    ("Eminem", "Dunyoning eng mashhur reperi.", "general"),
    ("Jastin Biber", "Mashhur kanadalik pop qo‘shiqchi.", "general"),
    ("Billi Aylish (Billie Eilish)", "Zamonaviy mashhur yosh qo‘shiqchi.", "general"),
    ("MrBeast", "Ulkan budjetli chaqiruv videolari bilan mashhur youtuber.", "general"),
    ("Khaby Lame", "Kulgili mimikasi bilan mashhur ijodkor.", "general"),
    ("IShowSpeed", "Hissiyotli reaksiyalari bilan mashhur strimer.", "general"),
    ("Lionel Messi", "Jahon chempioni bo‘lgan afsonaviy futbolchi.", "sport"),
    ("Krishtianu Ronaldu", "Futbol tarixidagi eng ko‘p gol urgan mashhur futbolchi.", "sport"),
]

# ================= JONSIZ NARSALAR =================
INANIMATE_ROLES: list[tuple[str, str, str]] = [
    ("Smartfon", "Hamma har kuni qo‘lidan qo‘ymaydigan aloqa va internet qurilmasi.", "general"),
    ("Noutbuk", "Olib yurishga qulay shaxsiy kompyuter.", "general"),
    ("Televizor", "Kino, futbol va ko‘rsatuvlar ko‘riladigan ekranli qurilma.", "general"),
    ("Muzlatkich", "Oziq-ovqatlarni sovuq holda saqlaydigan oshxona texnikasi.", "general"),
    ("Kir yuvish mashinasi", "Kiyimlarni avtomatik yuvib beradigan maishiy texnika.", "general"),
    ("Konditsioner", "Xona havosini sovitadigan yoki isitadigan qurilma.", "general"),
    ("Changyutkich", "Uydagi chang va kirlarni tortib tozalaydigan qurilma.", "general"),
    ("Quloqchin (Naushnik)", "Musiqa eshitish uchun quloqqa taqiladigan qurilma.", "general"),
    ("Fotoapparat", "Rasmga oladigan qurilma.", "general"),
    ("Soat (Qo‘l soati)", "Vaqtni ko‘rsatadigan, bilakka taqiladigan buyum.", "general"),
    ("Powerbank", "Telefonga quvvat beradigan ko‘chma batareya.", "general"),
    ("Mikroto‘lqinli pech", "Ovqatni tez isitadigan oshxona qurilmasi.", "general"),
    ("Avtomobil (Mashina)", "To‘rt g‘ildirakli eng keng tarqalgan transport vositasi.", "general"),
    ("Samolyot", "Osmonda uchadigan tezkor yo‘lovchi transporti.", "general"),
    ("Poyezd", "Temir yo‘lda yuradigan uzun transport.", "general"),
    ("Velosiped", "Ikki g‘ildirakli, pedal bosib haydaladigan transport.", "general"),
    ("Mototsikl", "Ikki g‘ildirakli motorli transport vositasi.", "general"),
    ("Kema", "Dengiz va okeanlarda suzadigan ulkan transport.", "general"),
    ("Vertolyot", "Parreklari yordamida uchadigan havo transporti.", "general"),
    ("Metro", "Yer ostida harakatlanadigan tezkor shahar poyezdi.", "general"),
    ("Avtobus", "Jamoat transporti sifatida yuradigan katta mashina.", "general"),
    ("Raketa", "Koinotga uchadigan apparat.", "general"),
    ("Kitob", "O‘qish va bilim olish uchun sahifalardan iborat buyum.", "general"),
    ("Ruchka", "Qog‘ozga yozish uchun ishlatiladigan buyum.", "general"),
    ("Kalit", "Eshik va qulflarni ochadigan metall buyum.", "general"),
    ("Ko‘zgu (Oyna)", "O‘z aksingizni ko‘rsatadigan shisha buyum.", "general"),
    ("Soyabon", "Yomg‘ir va qordan saqlaydigan ochilib-yopiladigan buyum.", "general"),
    ("Yostiq", "Uxlaganda bosh ostiga qo‘yiladigan yumshoq buyum.", "general"),
    ("Ko‘rpa", "Uxlaganda ustiga yopiladigan issiq buyum.", "general"),
    ("Stul", "O‘tirish uchun mo‘ljallangan mebel.", "general"),
    ("Stol", "Ustiga narsa qo‘yish yoki ishlash uchun mebel.", "general"),
    ("Choynak", "Choy damlanadigan yoki suv qaynatiladigan idish.", "general"),
    ("Piyola", "Choy va ichimlik ichiladigan idish.", "general"),
    ("Qoshiq", "Suyuq ovqat va shirinlik yeyish uchun anjom.", "general"),
    ("Pichoq", "Kesish uchun ishlatiladigan tig‘li anjom.", "general"),
    ("Qaychi", "Qog‘oz yoki mato kesadigan ikki tig‘li asbob.", "general"),
    ("Tarozi", "Og‘irlikni o‘lchaydigan asbob.", "general"),
    ("Lampochka", "Xonani yoritadigan elektr manbai.", "general"),
    ("Gitara", "Torli mashhur musiqa asbobi.", "general"),
    ("Pianino", "Oq va qora klavishli musiqa asbobi.", "general"),
    ("Doira", "Milliy zarbli musiqa asbobi.", "general"),
    ("Dutor", "Ikki torli milliy musiqa asbobi.", "general"),
    ("Skripka", "Kamonda chalinadigan torli musiqa asbobi.", "general"),
    ("Futbol to‘pi", "Oyoq bilan tepib o‘ynaladigan dumaloq sport to‘pi.", "general"),
    ("Shaxmat taxtasi", "64 katakli aql o‘yini taxtasi.", "general"),
    ("Raketka", "Tennis yoki stol tennisi o‘ynaladigan anjom.", "general"),
    ("Gantel", "Mushaklarni mashq qildirish uchun sport anjomi.", "general"),
    ("Quyosh", "Quyosh sistemasining markazidagi issiq va yorug‘ yulduz.", "general"),
    ("Oy", "Yerning tabiiy yo‘ldoshi.", "general"),
    ("Yulduz", "Kechasi osmonda miltillab ko‘rinadigan osmon jismi.", "general"),
    ("Bulut", "Osmonda suzib yuradigan suv bug‘lari to‘plami.", "general"),
    ("Yomg‘ir", "Bulutlardan yog‘adigan tabiiy suv tomchilari.", "general"),
    ("Qor", "Qishda yog‘adigan oq kristall yog‘in.", "general"),
    ("Kamalak", "Yomg‘irdan keyin osmonda paydo bo‘ladigan rang-barang yoy.", "general"),
    ("Tog‘", "Yer yuzasining baland ko‘tarilgan qismi.", "general"),
    ("Daryo", "Tabiiy oqar suv oqimi.", "general"),
    ("Okean", "Yer yuzidagi eng ulkan suv havzasi.", "general"),
    ("Olov", "Issiqlik va yorug‘lik beruvchi yonish hodisasi.", "general"),
    ("Tosh", "Qattiq tabiiy mineral yoki jins bo‘lagi.", "general"),
    ("Ko‘zoynak", "Ko‘rish yoki quyoshdan himoyalanish uchun taqiladigan buyum.", "general"),
    ("Kepka / Shapka", "Boshga kiyiladigan bosh kiyim.", "general"),
    ("Krossovka", "Sport va kundalik kiyish uchun qulay oyoq kiyim.", "general"),
    ("Galstuk", "Ko‘ylak yoqasiga taqiladigan rasmiy aksessuar.", "general"),
    ("Kamar", "Shim yoki kiyim beliga taqiladigan belbog‘.", "general"),
    ("Sumka / Ryukzak", "Narsalar va kitoblarni solib yuradigan buyum.", "general"),
    ("Qo‘lqop", "Qo‘lni sovuq yoki himoya uchun kiydiriladigan buyum.", "general"),
    ("Sharf", "Bo‘yinga o‘raladigan iliq yoki bezak mato.", "general"),
    ("Non", "Dasturxonning asosiy oziq-ovqat mahsuloti.", "general"),
    ("Palov (Osh)", "Guruch, go‘sht, sabzi va yog‘dan tayyorlanadigan milliy taom.", "general"),
    ("Tarvuz", "Yozda pishadigan, ichi qizil va suvli poliz mahsuloti.", "general"),
    ("Olma", "Kundalik keng iste’mol qilinadigan shirin yoki nordon meva.", "general"),
    ("Muzqaymoq", "Sovuq holda iste’mol qilinadigan shirin desert.", "general"),
    ("Choy", "Issiq holda damlab ichiladigan mashhur ichimlik.", "general"),
    ("Kofe", "Tetiklantiruvchi issiq ichimlik.", "general"),
    ("Shokolad", "Kakaodan tayyorlanadigan shirinlik.", "general"),
]

ROLE_HINTS: dict[str, str] = {
    "Amir Temur": "XIV asrda markazi Samarqand bo‘lgan qudratli saltanat tuzgan buyuk sarkarda.",
    "Alisher Navoiy": "«Xamsa» asarini yaratgan buyuk o‘zbek shoiri va mutafakkiri.",
    "Zahiriddin Muhammad Bobur": "«Boburnoma» muallifi va Hindistonda buyuk saltanatga asos solgan shaxs.",
    "Mirzo Ulug‘bek": "Samarqandda rasadxona qurdirgan astronom va hukmdor.",
    "Abu Ali ibn Sino": "«Tib qonunlari» asari bilan dunyoga tanilgan buyuk tabib.",
    "Al-Xorazmiy": "Algebra faniga asos solgan buyuk matematik olim.",
    "Jaloliddin Manguberdi": "Xorazmshohlar davlatining jasur so‘nggi hukmdori va sarkardasi.",
    "Sulton Sulaymon": "Usmonli imperiyasining eng uzoq hukmronlik qilgan mashhur sultoni.",
    "Konfutsiy": "Qadimgi Xitoyning odob-axloq va davlat boshqaruvi haqidagi mashhur faylasufi.",
    "Aristotel": "Qadimgi yunon faylasufi, Iskandar Zulqarnaynning ustozi.",
    "Lionel Messi": "Jahon chempionligini qo‘lga kiritgan mashhur argentinalik futbolchi.",
    "Krishtianu Ronaldu": "Futbol tarixida eng ko‘p rasmiy gol urgan mashhur futbolchi.",
    "Diyora Keldiyorova": "Olimpiya chempioni bo‘lgan o‘zbekistonlik dzyudochi.",
    "Shum bola (Qoravoy)": "O‘zbek adabiyoti va kinosidagi sho‘x, topqir sarguzasht qahramoni.",
    "Hoshimjon («Sariq devni minib»)": "Sehrli telefon topib olgan mashhur o‘zbek qahramoni.",
    "Smartfon": "Har kuni ko‘pchilik qo‘lida olib yuradigan sensorli aloqa qurilmasi.",
    "Noutbuk": "Batareya bilan ishlaydigan, olib yurishga qulay shaxsiy kompyuter.",
    "Palov (Osh)": "Qozonda guruch, sabzi va go‘shtdan tayyorlanadigan eng mashhur milliy taom.",
    "Soyabon": "Yomg‘ir va quyoshdan saqlash uchun ustga tutiladigan buklanuvchi buyum.",
}


def esc(text: str) -> str:
    return html.escape(str(text))


def get_role_hint(role_name: str, role_desc: str, pool_title: str) -> str:
    if role_name in ROLE_HINTS:
        return ROLE_HINTS[role_name]
    first_char = role_name.strip()[:1].upper() if role_name.strip() else "?"
    letter_cnt = len(role_name.strip())
    return (
        f"Bu rol <b>{esc(pool_title)}</b> bo‘limiga tegishli, nomi <b>«{esc(first_char)}»</b> "
        f"harfi bilan boshlanadi ({letter_cnt} belgi). Ta’rif yo‘nalishi: <i>{esc(role_desc[:75])}...</i>"
    )


# Uzbek given names are kept out of the existing random and famous-person pools.
UZBEK_NAMES: list[tuple[str, str, str]] = [
    (name, f"{kind} ismi. Oxirgi harfi «{name[-1]}».", "general")
    for kind, names in (
        ("O‘g‘il bola", (
            "Abdulla Abdulaziz Abror Akbar Akmal Alisher Anvar Asadbek Asilbek Aziz "
            "Bahodir Bekzod Bobur Botir Davron Diyor Dilshod Doniyor Doston Elyor "
            "Farrux Firdavs Furqat Hasan Husan Ikrom Ilhom Islom Jasur Javohir "
            "Kamol Laziz Miraziz Mirjalol Murod Nodir Odil Olim Otabek Oybek "
            "Rustam Sanjar Sardor Shavkat Sherzod Shohruh Temur Ulug‘bek Umid Zafar "
            "O‘ktam Sherali Maqsud "
            "Muhammad Muhammadali Mustafo Abdulloh Ibrohim Yusuf Imron Ismoil Bilol Behruz "
            "Shoxjahon Jaxongir Javlon Shodiyor Sirojiddin O‘ktamjon Shohjahon Asror Suhrob Mirzo "
            "Azizbek Asliddin Akobir Abrorbek Jamshid Sanjarbek Javohirbek Akrom Shodmon O‘tkir"
        )),
        ("Qiz bola", (
            "Adiba Asal Aziza Barno Bonu Dildora Dilnoza Dilrabo Dilshoda Feruza "
            "Gavhar Gulbahor Gulnoza Gulrux Iroda Kamola Laylo Lola Madina Maftuna "
            "Malika Marjona Mohira Munisa Nafisa Nigora Nilufar Nodira Nozima Oydin "
            "Rayhona Sabina Saida Sevara Shahlo Shahnoza Shirin Sitora Sojida Surayyo "
            "Umida Xadicha Yulduz Zarnigor Zarina Zebo Zilola Zulfiya Zuxra Oysara "
            "Charos Fotima Laziza Ozoda "
            "Zaynab Maryam Muslima Hadicha Robiya Soliha Yasmina Mohinur Mubinaxon Shahrizoda "
            "Mohichehra Sevinch Diyora Shabnam Gulchehra Mohlaroyim Parizoda Go‘zal Nozimaoy Ruxshona "
            "Shahzoda Muxlisa Mohiniso Nargiza Lobar Gulsanam Xurshida Umidaxon Farangiz Iffat"
        )),
    )
    for name in names.split()
]


MODE_POOLS: dict[str, tuple[str, list[tuple[str, str, str]]]] = {
    "random": ("🎲 Asosiy o‘yin (Random)", ROLES),
    "football": ("⚽ Futbol olami", FOOTBALL_ROLES),
    "cartoon": ("🧸 Multik qahramonlar", CARTOON_ROLES),
    "movies": ("🎬 Kino qahramonlari", MOVIE_CHARACTER_ROLES),
    "actors": ("🌟 Aktyorlar", ACTOR_ROLES),
    "uzbek": ("🇺🇿 O‘zbekiston olami", UZBEK_ROLES),
    "famous": ("🌍 Mashhur shaxslar", FAMOUS_PEOPLE_ROLES),
    "uznames": ("🔤 O‘zbek ismlari", UZBEK_NAMES),
    "inanimate": ("📦 Jonsiz narsalar", INANIMATE_ROLES),
}

MODE_GOALS: dict[str, str] = {
    "random": "Aralash mavzulardan turli shaxs, qahramon yoki buyumlar topiladi.",
    "football": "Futbolchilar, murabbiylar yoki futbol klublari topiladi.",
    "cartoon": "Multfilmlardagi mashhur qahramonlar topiladi.",
    "movies": "Film va seriallardagi mashhur qahramonlar topiladi.",
    "actors": "Kino va serial aktyor/aktrisalari topiladi.",
    "uzbek": "O‘zbekistonlik mashhur shaxslar, ijodkorlar, sportchilar yoki qahramonlar topiladi.",
    "famous": "Jahon tarixi, ilm-fan, biznes, san’at va sport yulduzlari topiladi.",
    "uznames": "Savollar orqali sizga berilgan o‘g‘il yoki qiz bola ismini toping.",
    "inanimate": "Turli buyum, texnika, transport, tabiat yoki yeguliklar topiladi.",
}


def get_mode_goal(mode: str) -> str:
    return MODE_GOALS.get(mode, MODE_GOALS["random"])


SHORT_BOT_DESCRIPTION = (
    "«Men kimman?» o‘yin boti va Mini App: guruhda yoki do‘stlar bilan xona ochib o‘ynang, kubok va olmos yig‘ing."
)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

games: dict[int, dict] = {}
rooms: dict[str, dict] = {}
room_locks: dict[str, asyncio.Lock] = {}
pending_guess: dict[int, int] = {}
offline_sessions: dict[int, dict] = {}


def get_room_lock(room_id: str) -> asyncio.Lock:
    lock = room_locks.get(room_id)
    if lock is None:
        lock = asyncio.Lock()
        room_locks[room_id] = lock
    return lock


def load_stats() -> dict:
    base = {
        "users": [],
        "started_users": [],
        "groups": [],
        "scores": {},
        "trophies": {},
        "diamonds": {},
        "wins": {},
        "games_played": {},
        "inventory": {},
        "titles": {},
        "active_title": {},
        "sub_bonus_claimed": [],
        "last_daily": {},
        "profiles": {},
        "group_scores": {},
        "legacy_migrated": False,
    }
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {
                    "users": list(data.get("users", [])),
                    "started_users": list(data.get("started_users", data.get("users", []))),
                    "groups": list(data.get("groups", [])),
                    "scores": dict(data.get("scores", {})),
                    "trophies": dict(data.get("trophies", {})),
                    "diamonds": dict(data.get("diamonds", {})),
                    "wins": dict(data.get("wins", {})),
                    "games_played": dict(data.get("games_played", {})),
                    "inventory": dict(data.get("inventory", {})),
                    "titles": dict(data.get("titles", {})),
                    "active_title": dict(data.get("active_title", {})),
                    "sub_bonus_claimed": list(data.get("sub_bonus_claimed", [])),
                    "last_daily": dict(data.get("last_daily", {})),
                    "profiles": dict(data.get("profiles", {})),
                    "group_scores": dict(data.get("group_scores", {})),
                    "legacy_migrated": bool(data.get("legacy_migrated", False)),
                    "progress_events": data.get("progress_events", {}),
                    "diamond_totals": data.get("diamond_totals", {}),
                    "feedback": data.get("feedback", []),
                    "extras": data.get("extras", {}),
                    "premium": data.get("premium", {}),
                    "role_overrides": data.get("role_overrides", {}),
                    "diagnostic_state": data.get("diagnostic_state", {}),
                    "reward_receipts": data.get("reward_receipts", {}),
                    "pending_rewards": data.get("pending_rewards", {}),
                    **({"economy_ledger": data["economy_ledger"]} if "economy_ledger" in data else {}),
                }
        except Exception as exc:
            raise RuntimeError("Statistics file could not be read; refusing to overwrite") from exc
    return base


def save_stats(data: dict, reason="unclassified"):
    global economy_previous
    import copy
    old_ledger = copy.deepcopy(data.get("economy_ledger"))
    next_balances = economy.capture(data, economy_previous, reason)
    try:
        _write_stats(data)
    except Exception:
        if old_ledger is None: data.pop("economy_ledger", None)
        else: data["economy_ledger"] = old_ledger
        raise
    economy_previous = next_balances

def _write_stats(data: dict):
    with open(STATS_FILE + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(STATS_FILE + ".tmp", STATS_FILE)


stats_data = load_stats()
economy_previous = economy.balances(stats_data)


def migrate_legacy_scores_to_group(chat_id: int):
    if stats_data.get("legacy_migrated"):
        return
    if stats_data.get("scores") and not stats_data.get("group_scores"):
        cid_str = str(chat_id)
        stats_data["group_scores"][cid_str] = dict(stats_data["scores"])
        stats_data["legacy_migrated"] = True
        save_stats(stats_data)


def mention(uid: int, name: str) -> str:
    return f'<a href="tg://user?id={uid}">{esc(name)}</a>'


def get_user_inv(uid_str: str) -> dict:
    inv = stats_data["inventory"].setdefault(uid_str, {"hints": 0, "rerolls": 0, "double": 0})
    inv.setdefault("hints", 0)
    inv.setdefault("rerolls", 0)
    inv.setdefault("double", 0)
    return inv


def get_active_title_label(uid_str: str) -> str:
    active_key = stats_data["active_title"].get(uid_str)
    for key, label, _ in TITLES_CATALOG:
        if key == active_key:
            return label
    return "Yangi o‘yinchi"


def add_diamonds(uid: int, amount: int, reason="game_reward"):
    if amount == 0:
        return
    uid_str = str(uid)
    cur = stats_data["diamonds"].get(uid_str, 0)
    stats_data["diamonds"][uid_str] = max(0, cur + amount)
    totals = stats_data.setdefault("diamond_totals", {})
    key = "issued" if amount > 0 else "spent"
    totals[key] = totals.get(key, 0) + abs(stats_data["diamonds"][uid_str] - cur)
    save_stats(stats_data, reason)


def add_trophies(uid: int, delta: int):
    uid_str = str(uid)
    cur = stats_data["trophies"].get(uid_str, 0)
    stats_data["trophies"][uid_str] = max(0, cur + delta)
    save_stats(stats_data)


def record_game_participation(uid: int, won: bool = False, persist=True):
    uid_str = str(uid)
    stats_data["games_played"][uid_str] = stats_data["games_played"].get(uid_str, 0) + 1
    month = time.strftime("%Y-%m", time.gmtime())
    event = stats_data.setdefault("progress_events", {}).setdefault(uid_str, {}).setdefault(month, {"games": 0, "wins": 0})
    event["games"] += 1
    event["wins"] += int(won)
    extra = stats_data.setdefault("extras", {}).setdefault(uid_str, {})
    history = extra.setdefault("history", [])
    upgrade.participation(stats_data, uid, won)
    league.played(stats_data, uid, won)
    upgrade.referral_verify(stats_data, uid)
    history.append({"ts": int(time.time()), "won": bool(won)})
    del history[:-2000]
    if won:
        stats_data["wins"][uid_str] = stats_data["wins"].get(uid_str, 0) + 1
    if persist: save_stats(stats_data)


def upsert_profile(user_id: int | None, full_name: str | None = None, username: str | None = None):
    if not user_id:
        return
    uid_str = str(user_id)
    prof = stats_data["profiles"].get(uid_str, {})
    changed = False

    if full_name and full_name.strip() and prof.get("name") != full_name.strip():
        prof["name"] = full_name.strip()
        changed = True

    clean_user = username.strip().lstrip("@") if username else ""
    if clean_user and prof.get("username") != clean_user:
        prof["username"] = clean_user
        changed = True

    if changed or uid_str not in stats_data["profiles"]:
        stats_data["profiles"][uid_str] = prof
        save_stats(stats_data)


def record_user(
    user_id: int | None,
    full_name: str | None = None,
    username: str | None = None,
    started_bot: bool = False,
):
    if not user_id:
        return
    uid_str = str(user_id)
    changed = False
    if uid_str not in stats_data["users"]:
        stats_data["users"].append(uid_str)
        changed = True
    if started_bot and uid_str not in stats_data["started_users"]:
        stats_data["started_users"].append(uid_str)
        changed = True
    if changed:
        save_stats(stats_data)
    upsert_profile(user_id, full_name, username)


def has_started_bot(user_id: int) -> bool:
    return str(user_id) in stats_data.get("started_users", [])


def record_group(chat_id: int):
    cid_str = str(chat_id)
    if cid_str not in stats_data["groups"]:
        stats_data["groups"].append(cid_str)
        save_stats(stats_data)


async def check_channel_subscribed(user_id: int) -> bool:
    try:
        m = await bot.get_chat_member(BONUS_CHANNEL_CHAT, user_id)
        return getattr(m, "status", None) in ("member", "administrator", "creator")
    except Exception:
        return False


async def check_bot_in_group(chat_id: int) -> bool:
    try:
        me = await bot.get_me()
        m = await bot.get_chat_member(chat_id, me.id)
        return getattr(m, "status", None) in ("member", "administrator", "creator")
    except Exception:
        return False


def add_points(
    user_id: int,
    pts: int,
    chat_id: int | None = None,
    full_name: str | None = None,
    username: str | None = None,
):
    uid_str = str(user_id)
    if chat_id is not None:
        migrate_legacy_scores_to_group(chat_id)

    stats_data["scores"][uid_str] = stats_data["scores"].get(uid_str, 0) + pts

    if chat_id is not None:
        cid_str = str(chat_id)
        g_map = stats_data["group_scores"].setdefault(cid_str, {})
        g_map[uid_str] = g_map.get(uid_str, 0) + pts

    save_stats(stats_data)
    upsert_profile(user_id, full_name, username)


async def resolve_display_name(uid_str: str) -> str:
    prof = stats_data["profiles"].get(uid_str, {})
    name = (prof.get("name") or "").strip()
    username = (prof.get("username") or "").strip().lstrip("@")

    if not name:
        try:
            chat_obj = await bot.get_chat(int(uid_str))
            fetched_name = (getattr(chat_obj, "full_name", None) or "").strip()
            fetched_user = (getattr(chat_obj, "username", None) or "").strip().lstrip("@")
            if fetched_name or fetched_user:
                upsert_profile(int(uid_str), fetched_name or None, fetched_user or None)
                prof = stats_data["profiles"].get(uid_str, {})
                name = (prof.get("name") or "").strip()
                username = (prof.get("username") or "").strip().lstrip("@")
        except Exception:
            pass

    if not name:
        name = f"@{username}" if username else "O‘yinchi"

    if username and not name.startswith("@"):
        return f"<b>{esc(name)}</b> (@{esc(username)})"
    return f"<b>{esc(name)}</b>"


GUIDE_TEXT = (
    "🎭 <b>«Men kimman?» o‘yin botiga xush kelibsiz!</b>\n\n"
    "📌 <b>O‘yin qanday o‘ynaladi?</b>\n"
    "1. O‘yin boshlanganda har bir ishtirokchiga <b>o‘zidan boshqa barchaning roli va qisqacha ta’rifi</b> ko‘rinadi. O‘z rolingizni faqat boshqalar biladi!\n"
    f"2. Navbati kelgan o‘yinchi <b>«Ha» yoki «Yo‘q»</b> deb javob beriladigan savol yozadi (<b>{TURN_TIMEOUT} soniya</b>).\n"
    f"3. Qolganlar <b>✅ Ha</b> yoki <b>❌ Yo‘q</b> deb ovoz beradi (<b>{VOTE_TIMEOUT} soniya</b>).\n"
    "4. Kimligingizni topganingizda navbatingizda <b>«💡 Javobni topdim»</b> ni bosing va javobni yozing!\n"
    f"5. Ketma-ket <b>{MAX_MISSED_TURNS} marta</b> navbatni o‘tkazgan o‘yinchi <b>o‘yindan chiqariladi</b>.\n"
    "6. <b>Oxirgi 1 kishi</b> topolmay qolganda o‘yin tugaydi va o‘sha o‘yinchi <b>yutqazgan</b> deb e’lon qilinadi.\n\n"
    "🔒 <b>Kirish shartlari:</b>\n"
    "• Har bir o‘yinchi botga <b>/start</b> bosgan va <b>@menkimman1oyini</b> kanaliga obuna bo‘lgan bo‘lishi kerak.\n"
    "• Guruh orqali boshlansa, bot o‘sha guruhda bo‘lishi shart.\n"
    "• App ichida barcha o‘yinchilar <b>erkin chat</b> yozishi mumkin."
)

START_TEXT = (
    "🎭 <b>«Men Kimman?» o‘yiniga xush kelibsiz!</b>\n\n"
    "Pastdagi <b>«🎮 Mini Appni ochish»</b> tugmasi orqali o‘yinga kiring, xona yarating yoki do‘stlaringiz xonasiga qo‘shiling!\n\n"
    "📌 <b>Muhim shartlar:</b>\n"
    "• Barcha o‘yinchilar botga <b>/start</b> bosgan va <b>@menkimman1oyini</b> kanaliga obuna bo‘lgan bo‘lishi kerak.\n"
    "• Guruhda o‘ynash uchun bot o‘sha guruhda bo‘lishi shart.\n"
    "• App ichida oddiy chat doim ochiq — navbatingiz bo‘lmasa ham yozishingiz mumkin!\n\n"
    "📢 Kanal: @menkimman1oyini | 👥 Guruh: @menkimmanofficial\n"
    "📖 Qoidalar uchun /help buyrug‘ini bosing."
)


def webapp_url_with_params(room_id: str | None = None, group_id: int | None = None) -> str:
    sep = "&" if "?" in WEBAPP_URL else "?"
    params = []
    if room_id:
        params.append(f"room={urllib.parse.quote(room_id)}")
    if group_id is not None:
        params.append(f"group_id={group_id}")
    return f"{WEBAPP_URL}{sep}{'&'.join(params)}" if params else WEBAPP_URL


def start_kb(room_id: str | None = None, lang: str = "uz") -> InlineKeyboardMarkup:
    labels = bot_locale.LABELS.get(lang, ("🎮 Mini Appni ochish", "💎 Profil va Balans", "🛒 Olmos Do‘koni", "🎁 Bepul Olmos", "🏆 Reyting (TOP-10)", "👥 Umumiy o‘yin guruhi", "📢 Kanal"))
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=labels[0],
                web_app=WebAppInfo(url=webapp_url_with_params(room_id=room_id)),
            )
        ],
        [
            InlineKeyboardButton(text=labels[1], callback_data="menu:profil"),
            InlineKeyboardButton(text=labels[2], callback_data="menu:shop"),
        ],
        [
            InlineKeyboardButton(text=labels[3], callback_data="menu:bonus"),
            InlineKeyboardButton(text=labels[4], callback_data="menu:top"),
        ],
        [
            InlineKeyboardButton(text=labels[5], url=GROUP_URL),
            InlineKeyboardButton(text=labels[6], url="https://t.me/menkimman1oyini"),
        ],
    ])


def shop_kb(lang: str = "uz") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"💡 {bot_locale.panel(lang, 'Maslahat') if lang != 'uz' else 'Sirli Maslahat'} ({HINT_COST} 💎)", callback_data="buy:hint")],
        [InlineKeyboardButton(text=f"🔄 {bot_locale.panel(lang, 'Rol almashtirish') if lang != 'uz' else 'Rolni almashtirish'} ({REROLL_COST} 💎)", callback_data="buy:reroll")],
        [InlineKeyboardButton(text=f"⚡ {bot_locale.panel(lang, '2x Mukofot')} ({DOUBLE_COST} 💎)", callback_data="buy:double")],
        [InlineKeyboardButton(text=f"🥉 {bot_locale.panel(lang, 'Tajribali o‘yinchi')} (100 💎)", callback_data="buy:title_experienced")],
        [InlineKeyboardButton(text=f"🥈 {bot_locale.panel(lang, 'Master Detektiv')} (300 💎)", callback_data="buy:title_detective")],
        [InlineKeyboardButton(text=f"🥇 {bot_locale.panel(lang, 'Afsona')} (700 💎)", callback_data="buy:title_legend")],
        [InlineKeyboardButton(text=f"👑 {bot_locale.panel(lang, 'VIP Qirol / Qirolicha')} (1500 💎)", callback_data="buy:title_vip")],
        [InlineKeyboardButton(text=f"⬅️ {bot_locale.panel(lang, 'Asosiy menyu')}", callback_data="menu:start")],
    ])


def bonus_kb(lang: str = "uz") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"📢 {bot_locale.panel(lang, 'Kanalga o‘tish')}", url="https://t.me/menkimman1oyini")],
        [InlineKeyboardButton(text=f"👥 {bot_locale.panel(lang, 'Guruhga o‘tish')}", url=GROUP_URL)],
        [InlineKeyboardButton(text=f"✅ {bot_locale.panel(lang, 'A’zolikni tekshirish')} (+{SUB_BONUS_DIAMONDS} 💎)", callback_data="bonus:check_sub")],
        [InlineKeyboardButton(text=f"📅 {bot_locale.panel(lang, 'Kunlik bonus')} (+{DAILY_BONUS_DIAMONDS} 💎)", callback_data="bonus:daily")],
        [InlineKeyboardButton(text=f"⬅️ {bot_locale.panel(lang, 'Asosiy menyu')}", callback_data="menu:start")],
    ])


def continue_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="▶️ Continue", callback_data="admin_continue")]
    ])


def newgame_choice_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Guruhning o‘zida o‘ynash", callback_data="ng_choice:group")],
        [InlineKeyboardButton(text="🎮 Mini App’da o‘ynash", callback_data="ng_choice:webapp")],
    ])


def mode_select_kb(prefix: str = "select_mode") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎲 Asosiy o‘yin (Random)", callback_data=f"{prefix}:random")],
        [InlineKeyboardButton(text="🔤 O‘zbek ismlari", callback_data=f"{prefix}:uznames")],
        [
            InlineKeyboardButton(text="🇺🇿 O‘zbekiston olami", callback_data=f"{prefix}:uzbek"),
            InlineKeyboardButton(text="🌍 Mashhur shaxslar", callback_data=f"{prefix}:famous"),
        ],
        [
            InlineKeyboardButton(text="📦 Jonsiz narsalar", callback_data=f"{prefix}:inanimate"),
            InlineKeyboardButton(text="⚽ Futbol olami", callback_data=f"{prefix}:football"),
        ],
        [
            InlineKeyboardButton(text="🧸 Multik qahramonlar", callback_data=f"{prefix}:cartoon"),
            InlineKeyboardButton(text="🎬 Kino qahramonlari", callback_data=f"{prefix}:movies"),
        ],
        [
            InlineKeyboardButton(text="🌟 Aktyorlar", callback_data=f"{prefix}:actors"),
            InlineKeyboardButton(text="🤝 Real hayotda o‘ynash", callback_data=f"{prefix}:reallife"),
        ],
    ])


def reallife_pool_kb(prefix: str = "rl_pool") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎲 Asosiy o‘yin (Random)", callback_data=f"{prefix}:random")],
        [InlineKeyboardButton(text="🔤 O‘zbek ismlari", callback_data=f"{prefix}:uznames")],
        [
            InlineKeyboardButton(text="🇺🇿 O‘zbekiston olami", callback_data=f"{prefix}:uzbek"),
            InlineKeyboardButton(text="🌍 Mashhur shaxslar", callback_data=f"{prefix}:famous"),
        ],
        [
            InlineKeyboardButton(text="📦 Jonsiz narsalar", callback_data=f"{prefix}:inanimate"),
            InlineKeyboardButton(text="⚽ Futbol olami", callback_data=f"{prefix}:football"),
        ],
        [
            InlineKeyboardButton(text="🧸 Multik qahramonlar", callback_data=f"{prefix}:cartoon"),
            InlineKeyboardButton(text="🎬 Kino qahramonlari", callback_data=f"{prefix}:movies"),
        ],
        [InlineKeyboardButton(text="🌟 Aktyorlar", callback_data=f"{prefix}:actors")],
    ])


async def is_group_admin(chat_id: int, user_id: int | None) -> bool:
    if not user_id:
        return False
    if user_id == OWNER_ID:
        return True
    try:
        member = await bot.get_chat_member(chat_id=chat_id, user_id=user_id)
        return member.status in ("administrator", "creator")
    except Exception:
        return False


def is_player_out(player: dict) -> bool:
    return bool(player.get("guessed") or player.get("eliminated"))


def join_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👨 O‘g‘il bola", callback_data="join_game:male"),
            InlineKeyboardButton(text="👩 Qiz bola", callback_data="join_game:female"),
        ]
    ])


def turn_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💡 Javobni topdim", callback_data="found_answer")]
    ])


def private_turn_kb(uid: int) -> InlineKeyboardMarkup:
    inv = get_user_inv(str(uid))
    rows = []
    if inv.get("hints", 0) > 0:
        rows.append([
            InlineKeyboardButton(
                text=f"💡 Maslahat ishlatish ({inv['hints']} ta bor)",
                callback_data="use_hint"
            )
        ])
    if inv.get("rerolls", 0) > 0:
        rows.append([
            InlineKeyboardButton(
                text=f"🔄 Rolni almashtirish ({inv['rerolls']} ta bor)",
                callback_data="use_reroll"
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def yes_no_kb(yes_cnt: int = 0, no_cnt: int = 0) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=f"✅ Ha ({yes_cnt})", callback_data="vote:yes"),
            InlineKeyboardButton(text=f"❌ Yo‘q ({no_cnt})", callback_data="vote:no"),
        ],
        [
            InlineKeyboardButton(text="⚡ Yakunlash", callback_data="finish_vote")
        ]
    ])


def guessed_vote_kb(win_cnt: int = 0, lose_cnt: int = 0) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=f"🏆 Topdi ({win_cnt})", callback_data="gvote:win"),
            InlineKeyboardButton(text=f"❌ Topmadi ({lose_cnt})", callback_data="gvote:lose"),
        ],
        [
            InlineKeyboardButton(text="⚡ Yakunlash", callback_data="finish_vote")
        ]
    ])


def current_player_id(game: dict) -> int:
    return game["order"][game["turn_idx"]]


def next_active_player_name(game: dict) -> str | None:
    n = len(game["order"])
    for step in range(1, n):
        idx = (game["turn_idx"] + step) % n
        uid = game["order"][idx]
        if not is_player_out(game["players"][uid]):
            return game["players"][uid]["name"]
    return None


def cancel_timer(game: dict):
    task = game.get("timer_task")
    if task and not task.done() and task is not asyncio.current_task():
        task.cancel()
    game["timer_task"] = None


def format_summary(players: dict) -> str:
    lines = []
    for p in players.values():
        t_delta = p.get("trophies_delta", 0)
        d_delta = p.get("diamonds_delta", 0)
        if p.get("guessed"):
            status = f"🏆 YUTDI (+{p.get('points', 0)} ball, +{t_delta} 🏆, +{d_delta} 💎)"
        elif p.get("eliminated"):
            status = f"🚫 CHIQARILDI ({t_delta} 🏆, +{d_delta} 💎)"
        else:
            status = f"💀 YUTQAZDI ({t_delta} 🏆, +{d_delta} 💎)"
        lines.append(
            f"• <b>{esc(p['name'])}</b> — <b>{esc(p['role'])}</b> ({status})\n"
            f"  <i>{esc(p['desc'])}</i>"
        )
    return "\n".join(lines)


def settle_player(game, uid, won, trophies, diamonds, pts=0, chat_id=None):
    match_id = game.setdefault("reward_match_id", uuid.uuid4().hex)
    def mutate():
        key = str(uid)
        if pts:
            scores = stats_data["scores"]
            scores[key] = scores.get(key, 0) + pts
            if chat_id is not None:
                group = stats_data["group_scores"].setdefault(str(chat_id), {})
                group[key] = group.get(key, 0) + pts
        record_game_participation(uid, won, persist=False)
    before_trophies = stats_data.get("trophies",{}).get(str(uid),0)
    result = rewards.settle(stats_data, match_id, uid, won, trophies, diamonds, mutate, save_stats)
    player = game["players"][uid]
    player.update(settled=True, trophies_delta=max(-before_trophies,result["trophies"]), diamonds_delta=result["diamonds"])
    return result


async def finalize_remaining_losers(chat_id: int | None, game: dict):
    for uid, p in game["players"].items():
        if not p.get("guessed") and not p.get("eliminated") and not p.get("settled"):
            settle_player(game, uid, False, -5, 3)


# ================= MINI APP XONALAR TIZIMI =================
def member(room, uid):
    return uid in room["players"] and not room["players"][uid].get("left")


def track_owner(room, uid):
    """Called under the room lock by authenticated members, including after restart."""
    if room["status"] not in ("lobby","playing") or not member(room,uid):
        return
    now = time.time()
    if uid == room["creator_id"]:
        room["owner_seen"] = now
    elif now-room.setdefault("owner_seen",now)>=90 and not is_player_out(room["players"][uid]):
        room.update(creator_id=uid, owner_seen=now)
        add_room_chat(room,None,"Tizim","Aloqa uzildi. Yangi xona egasi — "+room["players"][uid]["name"],"system")


def active_room(uid):
    return next((rid for rid, r in rooms.items()
                 if r["status"] in ("lobby","playing") and member(r,uid)), "")


def reject(message):
    return web.json_response({"ok":False,"error":message},status=409)


async def leave_player(rid, room, uid):
    current = room_current_uid(room)
    if room["status"] == "lobby":
        room["order"].remove(uid)
        del room["players"][uid]
    else:
        room["players"][uid].update(left=True, eliminated=True)
        room["votes"].pop(uid,None)
    room.get("typing",{}).pop(str(uid),None)
    peers = [i for i in room["order"] if member(room,i)]
    if not peers:
        room.update(status="cancelled",phase="cancelled",lobby_deadline=0,deadline=0)
        if room.get("lobby_timer_task"):
            room["lobby_timer_task"].cancel()
        cancel_room_timer(room)
        notify_room(room)
        return
    if uid == room["creator_id"]:
        owner = next((i for i in peers if not is_player_out(room["players"][i])),peers[0])
        room.update(creator_id=owner,owner_seen=time.time())
        add_room_chat(room,None,"Tizim","Yangi xona egasi — "+room["players"][owner]["name"],"system")
    if room["status"] == "playing":
        active = [i for i in peers if not is_player_out(room["players"][i])]
        if len(active)<=1 or current==uid:
            if len(active)<=1:
                room.update(status="finished",phase="finished",deadline=0)
                cancel_room_timer(room)
                add_room_chat(room,None,"Tizim","O‘yinchi chiqdi. O‘yin to‘xtatildi.","system")
            else:
                await room_advance_turn_unlocked(rid,room)
        elif room["phase"].startswith("voting") and all(i in room["votes"] for i in active if i!=current):
            await room_resolve_votes_unlocked(rid,room)
    notify_room(room)


async def rematch(old, uid):
    if old["status"]!="finished" or not member(old,uid) or upgrade.root(stats_data).get("maintenance"):
        return reject("Revansh hozir mumkin emas")
    if sum(member(old,i) for i in old["order"])<2:
        return reject("Revansh uchun kamida ikki o‘yinchi kerak. Yangi xona oching.")
    eligible,_,_ = await ensure_player_eligibility(uid,group_id=old.get("group_id"))
    if not eligible:
        return reject("Kirish shartlari bajarilmagan")
    rid = old.get("next_room")
    if active_room(uid) and active_room(uid)!=rid:
        return reject("Avval faol xonadan chiqing")
    p = old["players"][uid]
    if rid not in rooms or rooms[rid]["status"]=="cancelled":
        rid = create_group_webapp_room(uid,p["name"],p.get("username",""),old.get("group_id"),old.get("group_title") or "Revansh",old["mode"],gender=p["gender"])
        old["next_room"]=rid
        rooms[rid]["theme"]=old.get("theme","default")
        rooms[rid]["rematch_ids"]=[i for i in old["order"] if member(old,i)]
        notify_room(old)
    async with get_room_lock(rid):
        new = rooms[rid]
        if active_room(uid) and active_room(uid)!=rid:
            return reject("Avval faol xonadan chiqing")
        if not member(new,uid):
            if new["status"]!="lobby":
                return reject("Revansh allaqachon boshlangan")
            new["players"][uid] = dict(name=p["name"], username=p.get("username",""),gender=p["gender"],role="",desc="",hint=None,points=0)
            new["order"].append(uid)
            add_room_chat(new,None,"Tizim",p["name"]+" revanshga qo‘shildi","system")
        if new["status"]=="lobby" and all(i in new["players"] for i in new["rematch_ids"]):
            await start_room_game_unlocked(rid,new)
        return web.json_response({"ok":True,"room":serialize_room_for_user(new,uid)})


async def api_league(request):
    user = await authenticate_request(request)
    if not user:
        return web.json_response({"ok":False},status=401)
    uid=user["id"]
    eligible,_,_ = await poll_eligibility_cache.get(
        (uid,None,has_started_bot(uid)), lambda: ensure_player_eligibility(uid,group_id=None))
    if not eligible:
        return reject("Kirish shartlari bajarilmagan")
    league.visit(stats_data,uid,save_stats)
    if request.method=="POST":
        b=await request.json()
        try:
            league.claim(stats_data,uid,b.get("key"),b.get("value"),save_stats)
        except ValueError as err:
            return reject(str(err))
    return web.json_response({"ok":True,**league.panel(stats_data,uid)},headers={"Cache-Control":"no-store"})


def create_group_webapp_room(
    creator_uid: int,
    creator_name: str,
    creator_username: str,
    group_id: int,
    group_title: str,
    mode: str = "random",
    *, gender: str,
) -> str:
    if gender not in ("male","female"):
        raise ValueError("Jinsingizni tanlang")
    room_id = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6))
    while room_id in rooms:
        room_id = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6))

    rooms[room_id] = {
        "room_id": room_id,
        "creator_id": creator_uid,
        "group_id": group_id,
        "group_title": group_title,
        "mode": mode if mode in MODE_POOLS else "random",
        "status": "lobby",
        "phase": "lobby",
        "players": {
            creator_uid: {
                "name": creator_name,
                "username": creator_username,
                "gender": gender,
                "role": "",
                "desc": "",
                "hint": None,
                "guessed": False,
                "eliminated": False,
                "missed_turns": 0,
                "points": 0,
                "trophies_delta": 0,
                "diamonds_delta": 0,
                "settled": False,
            }
        },
        "order": [creator_uid],
        "turn_idx": 0,
        "turn_seq": 0,
        "guessed_count": 0,
        "current_question": None,
        "guess_text": None,
        "votes": {},
        "deadline": 0,
        "timer_task": None,
        "chat": [
            {
                "id": 1,
                "uid": None,
                "name": "Tizim",
                "text": f"🏠 {group_title} guruhi uchun #{room_id} xona ochildi! Barcha ishtirokchilar shu xonaga kiring.",
                "kind": "system",
                "ts": int(time.time()),
            }
        ],
    }
    rooms[room_id]["lobby_deadline"] = time.time() + 300
    rooms[room_id]["lobby_timer_task"] = asyncio.create_task(room_lobby_timer(room_id))
    return room_id


# Keep asyncio objects out of the persisted room checkpoint.
_room_changes: dict[int, asyncio.Event] = {}


def notify_room(room: dict):
    room["revision"] = max(room.get("revision", 0) + 1, time.time_ns() // 1000)
    event = _room_changes.pop(id(room), None)
    if event is not None:
        event.set()


async def api_room_updates(request: web.Request) -> web.Response:
    """Wait without holding the room lock, then return a player-specific view."""
    user = verify_telegram_init_data(request.headers.get("X-Telegram-Init-Data", ""))
    if not user:
        return web.json_response({"ok": False}, status=401)
    uid = user["id"]
    rid = request.query.get("room", "").strip().upper()
    since = request.query.get("since")
    missing = web.json_response({"ok": False}, status=404)
    if rid not in rooms:
        return missing
    lock = get_room_lock(rid)
    async with lock:
        room = rooms.get(rid)
        if not room or not member(room,uid):
            return missing
        track_owner(room,uid)
        if since != str(room.get("revision", 0)) or room["status"] != "playing":
            return web.json_response({"ok": True, "room": serialize_room_for_user(room, uid)})
        event = _room_changes.setdefault(id(room), asyncio.Event())
    try:
        await asyncio.wait_for(event.wait(), timeout=12)
    except asyncio.TimeoutError:
        pass
    async with lock:
        if rooms.get(rid) is not room or not member(room,uid):
            if _room_changes.get(id(room)) is event and rooms.get(rid) is not room:
                _room_changes.pop(id(room), None)
            return missing
        if since == str(room.get("revision", 0)) and room["status"] == "playing":
            return web.json_response({"ok": True})
        return web.json_response({"ok": True, "room": serialize_room_for_user(room, uid)})


def update_highlight(room, msgs, archived=False):
    key = "archived_best" if archived else "highlight"
    best = room.get("archived_best") or {}
    for msg in msgs:
        n=len(msg.get("reactions",{}))
        if msg.get("kind")=="question" and n>best.get("count",0):
            best=dict(name=msg["name"],text=msg["text"],count=n)
    room[key]=best or None


def add_room_chat(room: dict, uid: int | None, name: str, text: str, kind: str = "chat"):
    msgs = room.setdefault("chat", [])
    notify_room(room)
    msgs.append({
        "id": (msgs[-1]["id"] if msgs else 0) + 1,
        "uid": uid,
        "name": name,
        "text": text,
        "kind": kind,
        "ts": int(time.time()),
        "reactions": {},
    })
    if len(msgs)>80 and msgs[0].get("kind")=="question":
        update_highlight(room,[msgs[0]],archived=True)
    if len(msgs) > 80:
        room["chat"] = msgs[-80:]


def cancel_room_timer(room: dict):
    task = room.get("timer_task")
    if task and not task.done() and task is not asyncio.current_task():
        task.cancel()
    room["timer_task"] = None


def room_current_uid(room: dict) -> int | None:
    if not room.get("order"):
        return None
    return room["order"][room["turn_idx"] % len(room["order"])]


async def room_turn_timer(room_id: str, turn_seq: int):
    try:
        await asyncio.sleep(recovery.remaining(rooms.get(room_id, {}).get("deadline"), TURN_TIMEOUT))
    except asyncio.CancelledError:
        return

    async with get_room_lock(room_id):
        room = rooms.get(room_id)
        if not room or room["status"] != "playing":
            return
        if room["turn_seq"] != turn_seq or room["phase"] != "waiting_question":
            return

        uid = room_current_uid(room)
        if uid is None or uid not in room["players"]:
            return

        player = room["players"][uid]
        player["missed_turns"] = player.get("missed_turns", 0) + 1
        name = player["name"]

        if player["missed_turns"] >= MAX_MISSED_TURNS:
            player["eliminated"] = True
            if not player.get("settled"):
                settle_player(room, uid, False, -5, 3)
            add_room_chat(
                room,
                None,
                "Tizim",
                f"🚫 {name} ketma-ket {MAX_MISSED_TURNS} marta navbatni o‘tkazib yubordi va o‘yindan chiqarildi! Rol: {player['role']}",
                "system",
            )
        else:
            add_room_chat(
                room,
                None,
                "Tizim",
                f"⏱️ {name} {TURN_TIMEOUT}s ichida savol bermadi ({player['missed_turns']}/{MAX_MISSED_TURNS}). Navbat keyingisiga o‘tadi.",
                "system",
            )

        await room_advance_turn_unlocked(room_id, room)


async def room_vote_timer(room_id: str, turn_seq: int):
    try:
        await asyncio.sleep(recovery.remaining(rooms.get(room_id, {}).get("deadline"), VOTE_TIMEOUT))
    except asyncio.CancelledError:
        return

    async with get_room_lock(room_id):
        room = rooms.get(room_id)
        if not room or room["status"] != "playing":
            return
        if room["turn_seq"] != turn_seq or not room["phase"].startswith("voting_"):
            return

        await room_resolve_votes_unlocked(room_id, room, auto_timeout=True)


async def room_advance_turn_unlocked(room_id: str, room: dict):
    cancel_room_timer(room)
    if room["status"] != "playing" or not room["order"]:
        return

    active = [uid for uid in room["order"] if not is_player_out(room["players"][uid])]
    if len(active) <= 1:
        await finalize_remaining_losers(room.get("group_id"), room)
        room["status"] = "finished"
        room["phase"] = "finished"
        room["deadline"] = 0
        if len(active) == 1:
            loser = room["players"][active[0]]
            add_room_chat(
                room,
                None,
                "Tizim",
                f"🏁 O‘yin tugadi! Oxirida qolib yutqazgan: {loser['name']} ({loser['role']}).",
                "system",
            )
        else:
            add_room_chat(room, None, "Tizim", "🏁 O‘yin yakunlandi!", "system")
        return

    room["turn_idx"] = (room["turn_idx"] + 1) % len(room["order"])
    while is_player_out(room["players"][room["order"][room["turn_idx"]]]):
        room["turn_idx"] = (room["turn_idx"] + 1) % len(room["order"])

    room["turn_seq"] += 1
    turn_seq = room["turn_seq"]
    room["phase"] = "waiting_question"
    room["current_question"] = None
    room["guess_text"] = None
    room["votes"] = {}
    room["deadline"] = time.time() + TURN_TIMEOUT

    cur_name = room["players"][room_current_uid(room)]["name"]
    add_room_chat(room, None, "Tizim", f"⏳ Navbat: {cur_name} ({TURN_TIMEOUT}s)", "system")
    room["timer_task"] = asyncio.create_task(room_turn_timer(room_id, turn_seq))


async def room_resolve_votes_unlocked(room_id: str, room: dict, auto_timeout: bool = False):
    cancel_room_timer(room)
    phase = room["phase"]
    if not phase.startswith("voting_"):
        return

    asker_id = room_current_uid(room)
    if asker_id is None or asker_id not in room["players"]:
        await room_advance_turn_unlocked(room_id, room)
        return

    asker = room["players"][asker_id]
    note = " (vaqt tugadi)" if auto_timeout else ""

    if phase == "voting_question":
        yes_cnt = sum(1 for v in room["votes"].values() if v == "yes")
        no_cnt = sum(1 for v in room["votes"].values() if v == "no")
        if yes_cnt == 0 and no_cnt == 0:
            verdict = "🤷 Ovoz berilmadi"
        elif yes_cnt > no_cnt:
            verdict = "✅ HA"
        elif no_cnt > yes_cnt:
            verdict = "❌ YO‘Q"
        else:
            verdict = "⚖️ TENG"

        add_room_chat(
            room,
            None,
            "Tizim",
            f"📊 {asker['name']} savoliga javob{note}: «{room['current_question']}» → {verdict} (Ha: {yes_cnt} | Yo‘q: {no_cnt})",
            "system",
        )
        await room_advance_turn_unlocked(room_id, room)

    elif phase == "voting_guess":
        win_cnt = sum(1 for v in room["votes"].values() if v == "win")
        lose_cnt = sum(1 for v in room["votes"].values() if v == "lose")

        if win_cnt > lose_cnt:
            asker["seconds"]=max(0,round(room.get("guess_at",time.time())-room.get("started_at",time.time())))
            asker["place"]=room["guessed_count"]+1
            asker["guessed"] = True
            pts = max(1, len(room["players"]) - room["guessed_count"])
            rank_idx = room["guessed_count"]
            room["guessed_count"] += 1
            asker["points"] = asker.get("points", 0) + pts
            base_trophies = 25 if rank_idx == 0 else (15 if rank_idx == 1 else 10)
            result = settle_player(room, asker_id, True, base_trophies, WIN_DIAMONDS, pts, room.get("group_id"))
            t_gain, d_gain, mult = result["trophies"], result["diamonds"], result["mult"]

            add_room_chat(
                room,
                None,
                "Tizim",
                f"🏆 {asker['name']} TOPDI! Javobi: {asker['role']} (+{pts} ball, +{t_gain} 🏆, +{d_gain} 💎){note}",
                "system",
            )
        else:
            add_room_chat(
                room,
                None,
                "Tizim",
                f"❌ {asker['name']} topa olmadi ({room['guess_text']}). Topdi: {win_cnt} | Topmadi: {lose_cnt}{note}",
                "system",
            )
        await room_advance_turn_unlocked(room_id, room)


def serialize_room_for_user(room: dict, uid: int) -> dict:
    mode_key = room.get("mode", "random")
    mode_title, _ = MODE_POOLS.get(mode_key, ("🎲 Asosiy o‘yin (Random)", ROLES))
    cur_uid = room_current_uid(room)
    is_playing = room.get("status") == "playing"

    players_list = []
    for pid in room.get("order", list(room.get("players", {}).keys())):
        p = room["players"].get(pid)
        if not p:
            continue
        is_self = pid == uid
        show_role = (uid in room.get("players", {}) and not is_self and room.get("status") == "playing") or (room.get("status") == "finished" and uid in room.get("players", {}))
        players_list.append({
            "uid": pid,
            "left":bool(p.get("left")),
            "voted":pid in room.get("votes",{}),
            "questions":p.get("questions",0),
            "place":p.get("place"),
            "seconds":p.get("seconds"),
            "typing_ms":max(0,int((room.get("typing",{}).get(str(pid),0)-time.time())*1000)),
            "cosmetics": visible_cosmetics(stats_data.get("extras", {}).get(str(pid), {})),
            "name": p["name"],
            "gender": p.get("gender", "male"),
            "is_self": is_self,
            "is_turn": is_playing and pid == cur_uid,
            "guessed": bool(p.get("guessed")),
            "eliminated": bool(p.get("eliminated")),
            "points": p.get("points", 0),
            "trophies_delta": p.get("trophies_delta", 0),
            "diamonds_delta": p.get("diamonds_delta", 0),
            "role": p["role"] if show_role else None,
            "desc": p["desc"] if show_role else None,
            "hint": p.get("hint") if is_self else None,
        })

    uid_str = str(uid)
    inv = get_user_inv(uid_str)
    timer_deadline = room.get("lobby_deadline", 0) if room.get("status") == "lobby" else room.get("deadline", 0)
    rem_sec = max(0, int((timer_deadline or 0) - time.time()))

    return {
        "room_id": room["room_id"],
        "rematch":len(room.get("rematch_ids",[])),
        "manual_cancel":bool(room.get("cancelled_manually")),
        "highlight":room.get("highlight") if room["status"]=="finished" else None,
        "revision": room.get("revision", 0),
        "creator_id": room["creator_id"],
        "group_id": room.get("group_id"),
        "group_title": room.get("group_title"),
        "mode": mode_key,
        "theme": normalize_theme(room.get("theme")),
        "mode_title": mode_title,
        "status": room["status"],
        "phase": room.get("phase", "lobby"),
        "turn_uid": cur_uid,
        "turn_seq": room.get("turn_seq", 0),
        "is_my_turn": is_playing and cur_uid == uid,
        "current_question": room.get("current_question"),
        "guess_text": room.get("guess_text"),
        "votes": {
            "yes": sum(1 for v in room.get("votes", {}).values() if v == "yes"),
            "no": sum(1 for v in room.get("votes", {}).values() if v == "no"),
            "win": sum(1 for v in room.get("votes", {}).values() if v == "win"),
            "lose": sum(1 for v in room.get("votes", {}).values() if v == "lose"),
            "my_vote": room.get("votes", {}).get(uid),
        },
        "rem_sec": rem_sec,
        "phase_seconds": TURN_TIMEOUT if room.get("phase") == "waiting_question" else VOTE_TIMEOUT,
        "players": players_list,
        "chat": [
            {
                **m,
                "reaction_counts": {
                    emoji: sum(1 for value in (m.get("reactions") or {}).values() if value == emoji)
                    for emoji in set((m.get("reactions") or {}).values())
                },
                "my_reaction": (m.get("reactions") or {}).get(str(uid)),
            }
            for m in room.get("chat", [])[-50:]
        ],
        "inventory": {
            "hints": inv.get("hints", 0),
            "rerolls": inv.get("rerolls", 0),
            "double": inv.get("double", 0),
        },
        "diamonds": stats_data["diamonds"].get(uid_str, 0),
        "trophies": stats_data["trophies"].get(uid_str, 0),
    }


def verify_telegram_init_data(init_data_raw: str) -> dict | None:
    if not init_data_raw:
        return None
    parsed = dict(urllib.parse.parse_qsl(init_data_raw, keep_blank_values=True))
    received_hash = parsed.pop("hash", None)
    if not received_hash:
        return None

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
    secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode("utf-8"), hashlib.sha256).digest()
    computed_hash = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(computed_hash, received_hash):
        return None

    user_json = parsed.get("user")
    if not user_json:
        return None
    try:
        user_obj = json.loads(user_json)
        uid = int(user_obj["id"])
        full_name = " ".join(
            part for part in [user_obj.get("first_name"), user_obj.get("last_name")] if part
        ).strip() or (user_obj.get("username") or "O‘yinchi")
        return {
            "id": uid,
            "full_name": full_name,
            "username": user_obj.get("username") or "",
        }
    except Exception:
        return None


async def authenticate_request(request: web.Request) -> dict | None:
    init_data = request.headers.get("X-Telegram-Init-Data", "")
    if not init_data and request.can_read_body:
        try:
            body = await request.json()
            init_data = body.get("initData", "")
        except Exception:
            pass
    user = verify_telegram_init_data(init_data)
    if user:
        record_user(user["id"], user["full_name"], user["username"])
    return user


async def ensure_player_eligibility(uid: int, group_id: int | None = None) -> tuple[bool, str, dict]:
    sub_ok = await check_channel_subscribed(uid)
    started_ok = has_started_bot(uid)
    group_ok = True
    group_title = None

    if group_id is not None:
        group_ok = await check_bot_in_group(group_id)
        try:
            g_chat = await bot.get_chat(group_id)
            group_title = getattr(g_chat, "title", None) or "Guruh"
        except Exception:
            group_title = "Guruh"

    me = await bot.get_me()
    ok = sub_ok and started_ok and group_ok
    return ok, "", {
        "ok": ok,
        "started_bot": started_ok,
        "subscribed_channel": sub_ok,
        "bot_in_group": group_ok,
        "group_title": group_title,
        "channel_username": BONUS_CHANNEL_CHAT,
        "channel_url": "https://t.me/menkimman1oyini",
        "bot_username": me.username,
    }


# ================= HTTP API HANDLERS =================
poll_eligibility_cache = performance.PollCache()

# Count authenticated Mini App sessions once per Telegram ID.
_last_seen = {}
_next_sweep = 0.0

def record_presence(uid, owner):
    global _next_sweep
    now = time.monotonic()
    _last_seen[uid] = now
    if now >= _next_sweep:
        for key, seen in list(_last_seen.items()):
            if now - seen >= 45:
                del _last_seen[key]
        _next_sweep = now + 45
    if uid != owner:
        return {}
    return {"admin_activity": {
        "online": sum(now - seen < 45 for seen in _last_seen.values()),
        "playing": sum(r.get("status") == "playing"
                       for pool in (rooms, games) for r in pool.values())
    }}

async def api_state(request: web.Request) -> web.Response:
    user = await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False, "error": "Telegram autentifikatsiyasi o‘tmadi."}, status=401)

    uid = user["id"]
    room_id = (request.query.get("room") or "").strip().upper()
    raw_gid = request.query.get("group_id")
    group_id = int(raw_gid) if raw_gid and raw_gid.lstrip("-").isdigit() else None

    eligible, _, reqs = await poll_eligibility_cache.get(
        (uid, group_id, has_started_bot(uid)),
        lambda: ensure_player_eligibility(uid, group_id=group_id),
    )
    if eligible:
        league.visit(stats_data,uid,save_stats)
    uid_str = str(uid)

    top_uids = performance.top_users(stats_data["trophies"], stats_data["scores"])
    top_list = []
    for idx, u_id in enumerate(top_uids):
        prof = stats_data["profiles"].get(u_id, {})
        private = upgrade.player(stats_data, u_id).get("private", False)
        top_list.append({
            "rank": idx + 1,
            "cosmetics": {} if private else visible_cosmetics(stats_data.get("extras", {}).get(u_id, {})),
            "name": "Maxfiy o‘yinchi" if private else (prof.get("name") or (f"@{prof.get('username')}" if prof.get("username") else "O‘yinchi")),
            "trophies": stats_data["trophies"].get(u_id, 0),
            "diamonds": 0 if private else stats_data["diamonds"].get(u_id, 0),
            "points": stats_data["scores"].get(u_id, 0),
        })

    room_payload = None
    invite_status = "missing"
    if not room_id:
        room_id = active_room(uid)
    if room_id and room_id in rooms:
        async with get_room_lock(room_id):
            if room_id in rooms:
                invite_status = rooms[room_id]["status"]
            if room_id in rooms and member(rooms[room_id],uid):
                track_owner(rooms[room_id],uid)
                room_payload = serialize_room_for_user(rooms[room_id], uid)

    return web.json_response({
        "ok": True,
        "eligible": eligible,
        **record_presence(uid, OWNER_ID),
        "requirements": reqs,
        "user": {
            "id": uid,
            "is_owner": uid == OWNER_ID,
            "cosmetics": visible_cosmetics(stats_data.get("extras", {}).get(uid_str, {})),
            "progress": progress_profile(uid),
            "name": user["full_name"],
            "username": user["username"],
            "title": get_active_title_label(uid_str),
            "trophies": stats_data["trophies"].get(uid_str, 0),
            "diamonds": stats_data["diamonds"].get(uid_str, 0),
            "points": stats_data["scores"].get(uid_str, 0),
            "wins": stats_data["wins"].get(uid_str, 0),
            "games_played": stats_data["games_played"].get(uid_str, 0),
            "inventory": get_user_inv(uid_str),
            "sub_bonus_claimed": uid_str in stats_data["sub_bonus_claimed"],
            "daily_remaining_sec": max(0, int(DAILY_COOLDOWN_SEC - (time.time() - stats_data["last_daily"].get(uid_str, 0)))),
        },
        "modes": [
            {"key": k, "title": v[0], "goal": get_mode_goal(k)}
            for k, v in MODE_POOLS.items()
        ],
        "shop": {
            "hint_cost": HINT_COST,
            "reroll_cost": REROLL_COST,
            "double_cost": DOUBLE_COST,
            "titles": [{"key": k, "label": lbl, "price": pr} for k, lbl, pr in TITLES_CATALOG],
            "owned_titles": stats_data["titles"].get(uid_str, []),
            "active_title": stats_data["active_title"].get(uid_str),
        },
        "top": top_list,
        "bot_username": reqs.get("bot_username", ""),
        "room": room_payload,
        "invite_status": invite_status,
        "event_appearance": upgrade.event_appearance(stats_data),
    })


async def api_room_create(request: web.Request) -> web.Response:
    if upgrade.root(stats_data).get("maintenance"):
        return web.json_response({"ok":False,"error":"Vaqtincha yopilgan"},status=503)
    body = await request.json()
    user = verify_telegram_init_data(body.get("initData", "")) or await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False, "error": "Autentifikatsiya xatosi."}, status=401)

    uid = user["id"]
    record_user(uid, user["full_name"], user["username"])
    raw_gid = body.get("group_id")
    group_id = int(raw_gid) if raw_gid is not None and str(raw_gid).lstrip("-").isdigit() else None

    eligible, _, reqs = await ensure_player_eligibility(uid, group_id=group_id)
    if not eligible:
        return web.json_response({"ok": False, "error": "Avval /start bosing va kanalga obuna bo‘ling.", "requirements": reqs}, status=403)

    if active_room(uid):
        return reject("Avval faol xonadan chiqing")
    mode = body.get("mode", "random")
    if mode not in MODE_POOLS:
        mode = "random"
    gender = body.get("gender")
    if gender not in ("male","female"):
        return reject("Jinsingizni tanlang")

    room_id = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6))
    while room_id in rooms:
        room_id = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6))

    group_title = reqs.get("group_title")
    rooms[room_id] = {
        "room_id": room_id,
        "creator_id": uid,
        "group_id": group_id,
        "group_title": group_title,
        "mode": mode,
        "theme": normalize_theme(body.get("theme")),
        "status": "lobby",
        "phase": "lobby",
        "players": {
            uid: {
                "name": user["full_name"],
                "username": user["username"],
                "gender": gender,
                "role": "",
                "desc": "",
                "hint": None,
                "guessed": False,
                "eliminated": False,
                "missed_turns": 0,
                "points": 0,
                "trophies_delta": 0,
                "diamonds_delta": 0,
                "settled": False,
            }
        },
        "order": [uid],
        "turn_idx": 0,
        "turn_seq": 0,
        "guessed_count": 0,
        "current_question": None,
        "guess_text": None,
        "votes": {},
        "deadline": 0,
        "timer_task": None,
        "chat": [
            {
                "id": 1,
                "uid": None,
                "name": "Tizim",
                "text": f"🏠 Xona #{room_id} yaratildi! Do‘stlaringizni taklif qiling.",
                "kind": "system",
                "ts": int(time.time()),
            }
        ],
    }

    rooms[room_id]["lobby_deadline"] = time.time() + 300
    rooms[room_id]["lobby_timer_task"] = asyncio.create_task(room_lobby_timer(room_id))
    me = await bot.get_me()
    invite_link = f"https://t.me/{me.username}?startapp=room_{room_id}"
    return web.json_response({
        "ok": True,
        "room_id": room_id,
        "invite_link": invite_link,
        "room": serialize_room_for_user(rooms[room_id], uid),
    })


async def api_room_join(request: web.Request) -> web.Response:
    body = await request.json()
    user = verify_telegram_init_data(body.get("initData", "")) or await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False, "error": "Autentifikatsiya xatosi."}, status=401)

    uid = user["id"]
    record_user(uid, user["full_name"], user["username"])
    room_id = (body.get("room_id") or "").strip().upper()
    if not room_id or room_id not in rooms:
        return web.json_response({"ok": False, "error": "Bunday xona topilmadi."}, status=404)

    async with get_room_lock(room_id):
        room = rooms.get(room_id)
        if not room:
            return web.json_response({"ok": False, "error": "Xona yopilgan."}, status=404)

        eligible, _, reqs = await ensure_player_eligibility(uid, group_id=room.get("group_id"))
        if not eligible:
            return web.json_response({"ok": False, "error": "Kirish shartlari bajarilmagan.", "requirements": reqs}, status=403)

        gender = body.get("gender")
        if active_room(uid) and active_room(uid)!=room_id:
            return web.json_response({"ok":False,"error":"Avval faol xonadan chiqing","active":active_room(uid)},status=409)
        if room.get("rematch_ids") and uid not in room["rematch_ids"]:
            return reject("Bu xona oldingi o‘yin ishtirokchilari uchun")
        if uid in room["players"] and not member(room,uid):
            return reject("Siz bu o‘yindan chiqdingiz")
        if uid not in room["players"]:
            if room["status"] != "lobby":
                return web.json_response({"ok": False, "error": "O‘yin allaqachon boshlangan."}, status=400)
            if gender not in ("male","female"):
                return reject("Jinsingizni tanlang")
            room["players"][uid] = {
                "name": user["full_name"],
                "username": user["username"],
                "gender": gender,
                "role": "",
                "desc": "",
                "hint": None,
                "guessed": False,
                "eliminated": False,
                "missed_turns": 0,
                "points": 0,
                "trophies_delta": 0,
                "diamonds_delta": 0,
                "settled": False,
            }
            room["order"].append(uid)
            add_room_chat(room, None, "Tizim", f"➕ {user['full_name']} o‘yinga qo‘shildi!", "system")

        return web.json_response({"ok": True, "room": serialize_room_for_user(room, uid)})


async def start_room_game_unlocked(room_id: str, room: dict) -> bool:
    """Start a lobby while its room lock is already held."""
    if room.get("status") != "lobby" or len(room.get("players", {})) < 2:
        return False

    room.setdefault("reward_match_id", uuid.uuid4().hex)
    pool = room.get("role_pool") or role_editor.effective(MODE_POOLS, stats_data, room.get("mode", "random"))
    room["role_pool"] = pool
    pids = list(room["order"])
    random.shuffle(pids)
    used_roles = set()
    sorted_pids = sorted(pids, key=lambda u: 0 if room["players"][u]["gender"] == "female" else 1)

    for p_uid in sorted_pids:
        gender = room["players"][p_uid]["gender"]
        if gender == "female":
            cands = [r for r in pool if r[2] != "sport" and r[0] not in used_roles]
            if not cands:
                cands = [r for r in pool if r[0] not in used_roles]
        else:
            cands = [r for r in pool if r[0] not in used_roles]
        if not cands:
            cands = list(pool)
        role, desc, _ = random.choice(cands)
        used_roles.add(role)
        room["players"][p_uid].update({
            "role": role, "desc": desc, "hint": None, "guessed": False,
            "eliminated": False, "missed_turns": 0, "trophies_delta": 0,
            "diamonds_delta": 0, "settled": False,
        })

    room["started_at"]=time.time()
    room["order"] = pids
    room["turn_idx"] = 0
    room["turn_seq"] = 1
    room["guessed_count"] = 0
    room["status"] = "playing"
    room["phase"] = "waiting_question"
    room["current_question"] = None
    room["guess_text"] = None
    room["votes"] = {}
    room["deadline"] = time.time() + TURN_TIMEOUT
    room["lobby_deadline"] = 0
    lobby_task = room.get("lobby_timer_task")
    if lobby_task and not lobby_task.done() and lobby_task is not asyncio.current_task():
        lobby_task.cancel()
    room["lobby_timer_task"] = None

    first_name = room["players"][pids[0]]["name"]
    add_room_chat(room, None, "Tizim", f"🚀 O‘yin boshlandi! Birinchi navbat: {first_name}", "system")
    cancel_room_timer(room)
    room["timer_task"] = asyncio.create_task(room_turn_timer(room_id, room["turn_seq"]))
    return True


async def room_lobby_timer(room_id: str):
    """Start automatically after five minutes, or cancel an undersized room."""
    try:
        await asyncio.sleep(recovery.remaining(rooms.get(room_id, {}).get("lobby_deadline"), 300))
    except asyncio.CancelledError:
        return

    async with get_room_lock(room_id):
        room = rooms.get(room_id)
        if not room or room.get("status") != "lobby":
            return
        if len(room.get("players", {})) < 2:
            room["status"] = "cancelled"
            room["phase"] = "cancelled"
            room["lobby_deadline"] = 0
            room["lobby_timer_task"] = None
            add_room_chat(room, None, "Tizim", "⛔ 5 daqiqa ichida kamida 2 o‘yinchi yig‘ilmadi. Xona bekor qilindi.", "system")
            return
        await start_room_game_unlocked(room_id, room)


async def api_room_start(request: web.Request) -> web.Response:
    body = await request.json()
    user = verify_telegram_init_data(body.get("initData", "")) or await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False, "error": "Autentifikatsiya xatosi."}, status=401)

    uid = user["id"]
    room_id = (body.get("room_id") or "").strip().upper()
    async with get_room_lock(room_id):
        room = rooms.get(room_id)
        if not room:
            return web.json_response({"ok": False, "error": "Xona topilmadi."}, status=404)
        if room["creator_id"] != uid and uid != OWNER_ID:
            return web.json_response({"ok": False, "error": "Faqat xona yaratuvchisi o‘yinni boshlay oladi."}, status=403)
        if len(room["players"]) < 2:
            return web.json_response({"ok": False, "error": "Kamida 2 o‘yinchi kerak."}, status=400)
        if room.get("status") != "lobby":
            return web.json_response({"ok": False, "error": "Xona kutish holatida emas."}, status=400)
        if not await start_room_game_unlocked(room_id, room):
            return web.json_response({"ok": False, "error": "O‘yinni boshlash imkoni bo‘lmadi."}, status=400)
        return web.json_response({"ok": True, "room": serialize_room_for_user(room, uid)})

async def api_room_chat(request: web.Request) -> web.Response:
    body = await request.json()
    user = verify_telegram_init_data(body.get("initData", "")) or await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False, "error": "Autentifikatsiya xatosi."}, status=401)

    uid = user["id"]
    room_id = (body.get("room_id") or "").strip().upper()
    text = (body.get("text") or "").strip()
    if not text:
        return web.json_response({"ok": False, "error": "Xabar bo‘sh bo‘lmasligi kerak."}, status=400)

    async with get_room_lock(room_id):
        room = rooms.get(room_id)
        if not room or not member(room,uid):
            return web.json_response({"ok": False, "error": "Xona yoki ishtirokchi topilmadi."}, status=404)
        nonce = body.get("client_id")
        if isinstance(nonce, str) and 0 < len(nonce) <= 64:
            if any(m.get("uid") == uid and m.get("client_id") == nonce for m in room.get("chat", [])):
                return web.json_response({"ok": True, "room": serialize_room_for_user(room, uid)})
        else:
            nonce = None
        ref=body.get("reply_to")
        parent=next((m for m in room["chat"] if m["id"]==ref),None)
        if ref is not None and not parent:
            return reject("Asl xabar eskirgan, javobni bekor qilib yuboring")
        room.get("typing",{}).pop(str(uid),None)
        add_room_chat(room, uid, room["players"][uid]["name"], text[:400], "chat")
        if parent:
            room["chat"][-1]["reply"] = dict(id=parent["id"],name=parent["name"],text=parent["text"][:110])
        if nonce:
            room["chat"][-1]["client_id"] = nonce
        return web.json_response({"ok": True, "room": serialize_room_for_user(room, uid)})


async def api_room_chat_react(request: web.Request) -> web.Response:
    body = await request.json()
    user = verify_telegram_init_data(body.get("initData", "")) or await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False, "error": "Autentifikatsiya xatosi."}, status=401)
    uid = user["id"]
    room_id = (body.get("room_id") or "").strip().upper()
    message_id = body.get("message_id")
    emoji = body.get("emoji")
    allowed = {"👍", "❤️", "😂", "🔥", "😮", "👏", "😢", "🎉"}
    if emoji not in allowed:
        return web.json_response({"ok": False, "error": "Bu emoji qo‘llab-quvvatlanmaydi."}, status=400)
    async with get_room_lock(room_id):
        room = rooms.get(room_id)
        if not room or not member(room,uid):
            return web.json_response({"ok": False, "error": "Xona yoki ishtirokchi topilmadi."}, status=404)
        msg = next((m for m in room.get("chat", []) if m.get("id") == message_id), None)
        if not msg:
            return web.json_response({"ok": False, "error": "Xabar topilmadi."}, status=404)
        reactions = msg.setdefault("reactions", {})
        key = str(uid)
        if reactions.get(key) == emoji:
            reactions.pop(key, None)
        else:
            reactions[key] = emoji
        update_highlight(room,room["chat"])
        notify_room(room)
        return web.json_response({"ok": True, "room": serialize_room_for_user(room, uid)})


async def api_room_action(request: web.Request) -> web.Response:
    body = await request.json()
    user = verify_telegram_init_data(body.get("initData", "")) or await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False, "error": "Autentifikatsiya xatosi."}, status=401)

    uid = user["id"]
    room_id = (body.get("room_id") or "").strip().upper()
    action = body.get("action", "")
    text = (body.get("text") or "").strip()

    async with get_room_lock(room_id):
        room = rooms.get(room_id)
        if not room or not member(room,uid):
            return reject("Siz bu xonada emassiz")
        if action!="leave" and uid==room["creator_id"]:
            track_owner(room,uid)
        if action == "set_gender":
            gender = body.get("gender")
            if room["status"] != "lobby":
                return reject("Tanlovni faqat o‘yin boshlanguncha o‘zgartirish mumkin")
            if gender not in ("male","female"):
                return reject("Jinsingizni tanlang")
            if room["players"][uid]["gender"] != gender:
                room["players"][uid]["gender"] = gender
                notify_room(room)
            return web.json_response({"ok":True,"room":serialize_room_for_user(room,uid)})
        if action == "rematch":
            return await rematch(room,uid)
        if action == "leave":
            if room["status"] in ("lobby","playing"):
                add_room_chat(room,None,"Tizim",room["players"][uid]["name"]+" chiqdi","system")
                await leave_player(room_id,room,uid)
            return web.json_response({"ok":True})
        if action=="end_room" and room["status"]=="lobby":
            if uid not in (room["creator_id"],OWNER_ID):
                return reject("Faqat xona egasi bekor qila oladi")
            if room.get("lobby_timer_task"):
                room["lobby_timer_task"].cancel()
            room.update(status="cancelled",phase="cancelled",lobby_deadline=0,lobby_timer_task=None, cancelled_manually=True)
            add_room_chat(room,None,"Tizim","Xona bekor qilindi","system")
            return web.json_response({"ok":True,"room":serialize_room_for_user(room,uid)})
        if room["status"] != "playing":
            return web.json_response({"ok": False, "error": "Faol o‘yin topilmadi."}, status=400)

        cur_uid = room_current_uid(room)
        phase = room["phase"]

        if action in ("ask_question", "submit_guess", "vote") and body.get("turn_seq") is not None and body.get("turn_seq") != room.get("turn_seq"):
            return web.json_response({"ok": False, "error": "Navbat o‘zgardi."}, status=409)

        player = room["players"][uid]
        if action=="typing":
            if room.get("typing",{}).get(str(uid),0)>time.time()+3 and body.get("on"):
                return web.json_response({"ok":True})
            room.setdefault("typing",{})[str(uid)]=time.time()+4 if body.get("on") else 0
            notify_room(room)
            return web.json_response({"ok":True})
        if action in ("use_hint","use_reroll"):
            if is_player_out(player) or phase!="waiting_question":
                return reject("Hozir bu amal mumkin emas")
            if action=="use_hint" and player.get("hint"):
                return reject("Bu rol uchun maslahat allaqachon olingan")
            if action=="use_reroll" and time.time()-player.get("reroll_at",0)<1:
                return reject("Rol hozirgina almashtirildi")
        if action == "ask_question":
            if uid != cur_uid or phase != "waiting_question":
                return web.json_response({"ok": False, "error": "Hozir savol berish navbatingiz emas."}, status=400)
            if not text:
                return web.json_response({"ok": False, "error": "Savol matnini kiriting."}, status=400)
            cancel_room_timer(room)
            room.get("typing",{}).pop(str(uid),None)
            room["players"][uid]["missed_turns"] = 0
            player["questions"]=player.get("questions",0)+1
            room["phase"] = "voting_question"
            room["current_question"] = text[:300]
            room["votes"] = {}
            room["deadline"] = time.time() + VOTE_TIMEOUT
            add_room_chat(room, uid, room["players"][uid]["name"], f"❓ Savol: {room['current_question']}", "question")
            room["timer_task"] = asyncio.create_task(room_vote_timer(room_id, room["turn_seq"]))

        elif action == "submit_guess":
            if uid != cur_uid or phase != "waiting_question":
                return web.json_response({"ok": False, "error": "Hozir javob aytish navbatingiz emas."}, status=400)
            if not text:
                return web.json_response({"ok": False, "error": "Taxminingizni yozing."}, status=400)
            cancel_room_timer(room)
            room.get("typing",{}).pop(str(uid),None)
            room["players"][uid]["missed_turns"] = 0
            room["phase"] = "voting_guess"
            room["guess_at"] = time.time()
            room["guess_text"] = text[:200]
            room["votes"] = {}
            room["deadline"] = time.time() + VOTE_TIMEOUT
            add_room_chat(room, uid, room["players"][uid]["name"], f"💡 Javobni topdim! Taxmin: {room['guess_text']}", "guess")
            room["timer_task"] = asyncio.create_task(room_vote_timer(room_id, room["turn_seq"]))

        elif action == "vote":
            vote_val = body.get("vote")
            if phase == "voting_question" and vote_val in ("yes", "no"):
                pass
            elif phase == "voting_guess" and vote_val in ("win", "lose"):
                pass
            else:
                return web.json_response({"ok": False, "error": "Ovoz berish hozir faol emas."}, status=400)
            if uid == cur_uid or is_player_out(room["players"][uid]):
                return web.json_response({"ok": False, "error": "Siz ovoz bera olmaysiz."}, status=403)
            room["votes"][uid] = vote_val
            notify_room(room)
            active_voters = [
                p_id for p_id in room["order"]
                if p_id != cur_uid and not is_player_out(room["players"][p_id])
            ]
            if active_voters and all(v_id in room["votes"] for v_id in active_voters):
                await room_resolve_votes_unlocked(room_id, room, auto_timeout=False)

        elif action == "use_hint":
            uid_str = str(uid)
            inv = get_user_inv(uid_str)
            if inv.get("hints", 0) <= 0:
                return web.json_response({"ok": False, "error": "Maslahatingiz yo‘q."}, status=400)
            p = room["players"][uid]
            pool_title = MODE_POOLS.get(room.get("mode", "random"), ("🎲 Asosiy o‘yin (Random)", ROLES))[0]
            p["hint"] = get_role_hint(p["role"], p["desc"], pool_title)
            inv["hints"] -= 1
            notify_room(room)
            save_stats(stats_data)

        elif action == "use_reroll":
            uid_str = str(uid)
            inv = get_user_inv(uid_str)
            if inv.get("rerolls", 0) <= 0:
                return web.json_response({"ok": False, "error": "Rol almashtirish imkoniyatingiz yo‘q."}, status=400)
            p = room["players"][uid]
            pool = room.get("role_pool") or role_editor.effective(MODE_POOLS, stats_data, room.get("mode", "random"))
            used = {pl.get("role") for pl in room["players"].values() if pl.get("role")}
            if p.get("gender") == "female":
                cands = [r for r in pool if r[2] != "sport" and r[0] not in used]
            else:
                cands = [r for r in pool if r[0] not in used]
            if not cands:
                return reject("Boshqa mos rol qolmadi. Imkoniyat saqlandi.")
            new_role, new_desc, _ = random.choice(cands)
            p["role"] = new_role
            p["desc"] = new_desc
            p["hint"] = None
            p["reroll_at"]=time.time()
            inv["rerolls"] -= 1
            save_stats(stats_data)
            add_room_chat(room, None, "Tizim", f"🔄 {p['name']} rolini almashtirdi!", "system")

        elif action == "end_room":
            if room["creator_id"] != uid and uid != OWNER_ID:
                return web.json_response({"ok": False, "error": "Faqat xona egasi o‘yinni tugata oladi."}, status=403)
            cancel_room_timer(room)
            room["status"] = "finished"
            room["phase"] = "finished"
            room["deadline"] = 0
            add_room_chat(room, None, "Tizim", "🛑 Xona egasi o‘yinni yakunladi.", "system")

        else:
            return web.json_response({"ok": False, "error": "Noma’lum amal."}, status=400)

        return web.json_response({"ok": True, "room": serialize_room_for_user(room, uid)})


async def api_shop_buy(request: web.Request) -> web.Response:
    if upgrade.root(stats_data).get("freeze"):
        return web.json_response({"ok":False,"error":"Vaqtincha yopilgan"},status=503)
    body = await request.json()
    user = verify_telegram_init_data(body.get("initData", "")) or await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False, "error": "Autentifikatsiya xatosi."}, status=401)

    uid = user["id"]
    uid_str = str(uid)
    item = body.get("item", "")
    diamonds = stats_data["diamonds"].get(uid_str, 0)
    inv = get_user_inv(uid_str)
    owned_titles = stats_data["titles"].setdefault(uid_str, [])

    if item == "hint":
        if diamonds < HINT_COST:
            return web.json_response({"ok": False, "error": f"Olmos yetarli emas ({HINT_COST} 💎 kerak)."}, status=400)
        economy.commit(stats_data, uid, -HINT_COST, "hint", lambda: inv.__setitem__("hints", inv.get("hints", 0) + 1), save_stats)
    elif item == "reroll":
        if diamonds < REROLL_COST:
            return web.json_response({"ok": False, "error": f"Olmos yetarli emas ({REROLL_COST} 💎 kerak)."}, status=400)
        economy.commit(stats_data, uid, -REROLL_COST, "reroll", lambda: inv.__setitem__("rerolls", inv.get("rerolls", 0) + 1), save_stats)
    elif item == "double":
        if diamonds < DOUBLE_COST:
            return web.json_response({"ok": False, "error": f"Olmos yetarli emas ({DOUBLE_COST} 💎 kerak)."}, status=400)
        economy.commit(stats_data, uid, -DOUBLE_COST, "double", lambda: inv.__setitem__("double", inv.get("double", 0) + 1), save_stats)
    else:
        matched = next((t for t in TITLES_CATALOG if t[0] == item), None)
        if not matched:
            return web.json_response({"ok": False, "error": "Mahsulot topilmadi."}, status=404)
        t_key, _, t_price = matched
        if t_key in owned_titles:
            stats_data["active_title"][uid_str] = t_key
            save_stats(stats_data)
        else:
            if diamonds < t_price:
                return web.json_response({"ok": False, "error": f"Olmos yetarli emas ({t_price} 💎 kerak)."}, status=400)
            def grant_title():
                owned_titles.append(t_key)
                stats_data["active_title"][uid_str] = t_key
            economy.commit(stats_data, uid, -t_price, "title", grant_title, save_stats)

    return web.json_response({
        "ok": True,
        "diamonds": stats_data["diamonds"].get(uid_str, 0),
        "inventory": get_user_inv(uid_str),
        "active_title": get_active_title_label(uid_str),
    })


async def api_bonus_claim(request: web.Request) -> web.Response:
    if upgrade.root(stats_data).get("freeze"):
        return web.json_response({"ok":False,"error":"Vaqtincha yopilgan"},status=503)
    body = await request.json()
    user = verify_telegram_init_data(body.get("initData", "")) or await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False, "error": "Autentifikatsiya xatosi."}, status=401)

    uid = user["id"]
    uid_str = str(uid)
    kind = body.get("kind", "")

    if kind == "sub":
        if uid_str in stats_data["sub_bonus_claimed"]:
            return web.json_response({"ok": False, "error": "Obuna bonusi allaqachon olingan."}, status=400)
        if not await check_channel_subscribed(uid):
            return web.json_response({"ok": False, "error": "Avval @menkimman1oyini kanaliga obuna bo‘ling!"}, status=400)
        if upgrade.root(stats_data).get("freeze") or uid_str in stats_data["sub_bonus_claimed"]:
            return web.json_response({"ok":False,"error":"Bonus mavjud emas"},status=409)
        economy.commit(stats_data, uid, SUB_BONUS_DIAMONDS, "subscription_bonus", lambda: stats_data["sub_bonus_claimed"].append(uid_str), save_stats)
        return web.json_response({"ok": True, "msg": f"+{SUB_BONUS_DIAMONDS} 💎 olmos berildi!", "diamonds": stats_data["diamonds"].get(uid_str, 0)})

    elif kind == "daily":
        last_d = stats_data["last_daily"].get(uid_str, 0)
        rem = int(DAILY_COOLDOWN_SEC - (time.time() - last_d))
        if rem > 0:
            return web.json_response({"ok": False, "error": f"Kunlik bonus hali ochilmadi ({rem // 3600}s {(rem % 3600) // 60}m)."}, status=400)
        economy.commit(stats_data, uid, DAILY_BONUS_DIAMONDS, "daily_bonus", lambda: stats_data["last_daily"].__setitem__(uid_str, time.time()), save_stats)
        return web.json_response({"ok": True, "msg": f"+{DAILY_BONUS_DIAMONDS} 💎 kunlik bonus berildi!", "diamonds": stats_data["diamonds"].get(uid_str, 0)})

    return web.json_response({"ok": False, "error": "Noma’lum bonus turi."}, status=400)


# ================= GURUH O'YIN FUNKSIYALARI =================
async def advance_turn(chat_id: int, chat_title: str):
    game = games.get(chat_id)
    if not game or game["status"] != "playing":
        return

    game["turn_idx"] = (game["turn_idx"] + 1) % len(game["order"])
    safe_title = chat_title or game.get("chat_title") or "Guruh"
    await next_turn(chat_id, safe_title)


async def turn_timer(chat_id: int, chat_title: str, turn_seq: int):
    try:
        await asyncio.sleep(recovery.remaining(games.get(chat_id, {}).get("deadline"), TURN_TIMEOUT))
    except asyncio.CancelledError:
        return

    try:
        game = games.get(chat_id)
        if not game or game["status"] != "playing":
            return
        if game["turn_seq"] != turn_seq or game["phase"] != "waiting_question":
            return

        uid = current_player_id(game)
        pending_guess.pop(uid, None)
        player = game["players"][uid]
        player["missed_turns"] = player.get("missed_turns", 0) + 1
        name = player["name"]

        if player["missed_turns"] >= MAX_MISSED_TURNS:
            player["eliminated"] = True
            if not player.get("settled"):
                settle_player(game, uid, False, -5, 3)
            await bot.send_message(
                chat_id,
                f"🚫 {mention(uid, name)} ketma-ket <b>{MAX_MISSED_TURNS} marta</b> savol bermagani uchun "
                f"<b>o‘yindan chiqarildi va yutqazdi</b> (-5 🏆, +3 💎)!\n"
                f"Roli: <b>{esc(player['role'])}</b>\n"
                f"<i>{esc(player['desc'])}</i>",
                parse_mode="HTML"
            )
        else:
            await bot.send_message(
                chat_id,
                f"⏱️ {mention(uid, name)} {TURN_TIMEOUT} soniyada savol bermadi "
                f"({player['missed_turns']}/{MAX_MISSED_TURNS}). Navbat keyingisiga o‘tadi!",
                parse_mode="HTML"
            )

        await advance_turn(chat_id, chat_title or game.get("chat_title") or "Guruh")
    except Exception:
        try:
            await bot.send_message(
                chat_id,
                "⚠️ Taymerda uzilish bo‘ldi. Davom ettirish uchun /continue bosing:",
                reply_markup=continue_kb(),
                parse_mode="HTML"
            )
        except Exception:
            pass


async def vote_timer(chat_id: int, chat_title: str, turn_seq: int):
    try:
        await asyncio.sleep(recovery.remaining(games.get(chat_id, {}).get("deadline"), VOTE_TIMEOUT))
    except asyncio.CancelledError:
        return

    try:
        game = games.get(chat_id)
        if not game or game["status"] != "playing":
            return
        if game["turn_seq"] != turn_seq or not game["phase"].startswith("voting_"):
            return

        await resolve_votes(chat_id, chat_title or game.get("chat_title") or "Guruh", auto_timeout=True)
    except Exception:
        try:
            await bot.send_message(
                chat_id,
                "⚠️ Ovoz taymerida uzilish bo‘ldi. Davom ettirish uchun /continue bosing:",
                reply_markup=continue_kb(),
                parse_mode="HTML"
            )
        except Exception:
            pass


async def next_turn(chat_id: int, chat_title: str):
    game = games.get(chat_id)
    if not game or game["status"] != "playing":
        return

    cancel_timer(game)
    safe_title = chat_title or game.get("chat_title") or "Guruh"

    active = [uid for uid in game["order"] if not is_player_out(game["players"][uid])]
    if len(active) <= 1:
        await finalize_remaining_losers(chat_id, game)
        loser_text = ""
        if len(active) == 1:
            loser_id = active[0]
            loser = game["players"][loser_id]
            loser_text = (
                f"💀 Oxirida qolib <b>yutqazgan</b>: {mention(loser_id, loser['name'])} "
                f"(<b>{esc(loser['role'])}</b>)\n\n"
            )

        summary = format_summary(game["players"])
        await bot.send_message(
            chat_id,
            f"🏁 <b>O‘yin tugadi!</b>\n\n{loser_text}📊 <b>Yakuniy natijalar:</b>\n\n{summary}",
            parse_mode="HTML"
        )
        for uid in game["order"]:
            pending_guess.pop(uid, None)
        games.pop(chat_id, None)
        return

    while is_player_out(game["players"][current_player_id(game)]):
        game["turn_idx"] = (game["turn_idx"] + 1) % len(game["order"])

    uid = current_player_id(game)
    name = game["players"][uid]["name"]
    upcoming = next_active_player_name(game)
    upcoming_line = f"\n⏭️ Keyingi navbat: <b>{esc(upcoming)}</b>" if upcoming else ""

    game["turn_seq"] += 1
    turn_seq = game["turn_seq"]
    game["phase"] = "waiting_question"
    game["current_question"] = None
    game["guess_text"] = None
    game["votes"] = {}
    game["poll_msg_id"] = None
    game["active_turn_chat"] = chat_id

    try:
        p_kb = private_turn_kb(uid)
        await bot.send_message(
            uid,
            f"🎯 <b>{esc(safe_title)}</b> — <b>SIZNING NAVBATINGIZ!</b>\n"
            f"• Savol berish uchun guruhdagi navbat xabariga <b>reply</b> qilib savol yozing ({TURN_TIMEOUT}s).\n"
            f"• Yoki guruhdagi <b>«Javobni topdim»</b> tugmasini bosing!",
            reply_markup=p_kb if p_kb.inline_keyboard else None,
            parse_mode="HTML"
        )
    except Exception:
        pass

    turn_msg = await bot.send_message(
        chat_id,
        f"🎤 <b>HOZIR NAVBAT:</b> {mention(uid, name)} (⏳ {TURN_TIMEOUT}s)\n"
        f"Savol yozing yoki javobni topgan bo‘lsangiz tugmani bosing:{upcoming_line}\n"
        f"💬 <i>Savol yuborish uchun shu xabarga reply qiling!</i>",
        reply_markup=turn_kb(),
        parse_mode="HTML"
    )
    game["turn_msg_id"] = turn_msg.message_id
    game["deadline"] = time.time() + TURN_TIMEOUT
    game["timer_task"] = asyncio.create_task(turn_timer(chat_id, safe_title, turn_seq))


async def resolve_votes(chat_id: int, chat_title: str, auto_timeout: bool = False):
    game = games.get(chat_id)
    if not game or not game["phase"].startswith("voting_"):
        return

    cancel_timer(game)
    phase = game["phase"]
    game["phase"] = "resolving"
    safe_title = chat_title or game.get("chat_title") or "Guruh"

    asker_id = current_player_id(game)
    asker = game["players"][asker_id]

    if game.get("poll_msg_id"):
        try:
            await bot.edit_message_reply_markup(chat_id, game["poll_msg_id"], reply_markup=None)
        except Exception:
            pass

    if phase == "voting_question":
        yes_cnt = sum(1 for v in game["votes"].values() if v == "yes")
        no_cnt = sum(1 for v in game["votes"].values() if v == "no")

        if yes_cnt == 0 and no_cnt == 0:
            verdict = "🤷 <b>Ovoz berilmadi!</b>"
        elif yes_cnt > no_cnt:
            verdict = "✅ <b>HA!</b>"
        elif no_cnt > yes_cnt:
            verdict = "❌ <b>YO‘Q!</b>"
        else:
            verdict = "⚖️ <b>TENG!</b>"

        note = " <i>(vaqt tugadi)</i>" if auto_timeout else ""
        await bot.send_message(
            chat_id,
            f"📊 {mention(asker_id, asker['name'])} savoliga javob{note}:\n"
            f"«<i>{esc(game['current_question'])}</i>»\n"
            f"Ha: {yes_cnt} | Yo‘q: {no_cnt} → {verdict}",
            parse_mode="HTML"
        )
        await advance_turn(chat_id, safe_title)

    elif phase == "voting_guess":
        win_cnt = sum(1 for v in game["votes"].values() if v == "win")
        lose_cnt = sum(1 for v in game["votes"].values() if v == "lose")
        note = " <i>(vaqt tugadi)</i>" if auto_timeout else ""

        if win_cnt > lose_cnt:
            asker["guessed"] = True
            pts = max(1, len(game["players"]) - game["guessed_count"])
            rank_idx = game["guessed_count"]
            game["guessed_count"] += 1
            asker["points"] = asker.get("points", 0) + pts
            base_trophies = 25 if rank_idx == 0 else (15 if rank_idx == 1 else 10)
            result = settle_player(game, asker_id, True, base_trophies, WIN_DIAMONDS, pts, chat_id)
            t_gain, d_gain, mult = result["trophies"], result["diamonds"], result["mult"]

            x2_note = " ⚡ <b>(2x faollashtirildi!)</b>" if mult == 2 else ""
            await bot.send_message(
                chat_id,
                f"🏆 <b>TABRIKLAYMIZ, {esc(asker['name'])} YUTDI (+{pts} ball, +{t_gain} 🏆, +{d_gain} 💎)!</b>{x2_note}{note}\n"
                f"Javobi: <b>{esc(asker['role'])}</b> (Topdi: {win_cnt} | Topmadi: {lose_cnt})\n"
                f"<i>{esc(asker['desc'])}</i>",
                parse_mode="HTML"
            )
        else:
            await bot.send_message(
                chat_id,
                f"❌ {mention(asker_id, asker['name'])} <b>topa olmadi!</b>{note}\n"
                f"Taxmini: <i>{esc(game['guess_text'])}</i>\n"
                f"Topdi: {win_cnt} | Topmadi: {lose_cnt} — navbat keyingisiga o‘tadi.",
                parse_mode="HTML"
            )
        await advance_turn(chat_id, safe_title)


async def trigger_continue(chat_id: int, chat_title: str) -> tuple[bool, str]:
    game = games.get(chat_id)
    if not game or game["status"] != "playing":
        return False, "Hozir bu guruhda faol o‘yin yo‘q."

    cancel_timer(game)
    safe_title = chat_title or game.get("chat_title") or "Guruh"
    phase = game.get("phase")

    if phase and phase.startswith("voting_"):
        await resolve_votes(chat_id, safe_title, auto_timeout=False)
        return True, "Ovoz berish yakunlandi va o‘yin davom ettirildi."

    if is_player_out(game["players"].get(current_player_id(game), {})):
        await advance_turn(chat_id, safe_title)
        return True, "Navbat keyingi faol o‘yinchiga o‘tkazildi."

    await next_turn(chat_id, safe_title)
    return True, "Navbat qayta davom ettirildi."


async def build_profil_text(uid: int, lang: str = "uz") -> str:
    uid_str = str(uid)
    label = await resolve_display_name(uid_str)
    trophies = stats_data["trophies"].get(uid_str, 0)
    diamonds = stats_data["diamonds"].get(uid_str, 0)
    perstat_pts = stats_data["scores"].get(uid_str, 0)
    wins = stats_data["wins"].get(uid_str, 0)
    played = stats_data["games_played"].get(uid_str, 0)
    title_label = get_active_title_label(uid_str)
    inv = get_user_inv(uid_str)
    save_stats(stats_data)
    return (
        f"💎 <b>{bot_locale.panel(lang, 'Profil va Balans')}</b>\n\n"
        f"👤 {label}\n"
        f"🎖 {bot_locale.panel(lang, 'Unvon')}: <b>{esc(title_label)}</b>\n"
        f"🏆 {bot_locale.panel(lang, 'Kuboklar')}: <b>{trophies}</b>\n"
        f"💎 {bot_locale.panel(lang, 'Olmoslar')}: <b>{diamonds}</b>\n"
        f"📊 {bot_locale.panel(lang, 'Perstat ball')}: <b>{perstat_pts}</b>\n"
        f"🎮 {bot_locale.panel(lang, 'O‘yinlar / G‘alabalar')}: <b>{played}</b> / <b>{wins}</b>\n\n"
        f"🎒 <b>{bot_locale.panel(lang, 'Zaxira buyumlar')}:</b>\n"
        f"• 💡 {bot_locale.panel(lang, 'Maslahat')}: <b>{inv.get('hints', 0)}{ ' ta' if lang == 'uz' else ''}</b>\n"
        f"• 🔄 {bot_locale.panel(lang, 'Rol almashtirish')}: <b>{inv.get('rerolls', 0)}{ ' ta' if lang == 'uz' else ''}</b>\n"
        f"• ⚡ {bot_locale.panel(lang, '2x Mukofot')}: <b>{inv.get('double', 0)}{ ' ta' if lang == 'uz' else ''}</b>"
    )


async def build_shop_text(uid: int, lang: str = "uz") -> str:
    uid_str = str(uid)
    diamonds = stats_data["diamonds"].get(uid_str, 0)
    inv = get_user_inv(uid_str)
    return (
        f"🛒 <b>{bot_locale.panel(lang, 'Olmos Do‘koni')}</b>\n"
        f"💎 {bot_locale.panel(lang, 'Sizning balansingiz')}: <b>{diamonds} {bot_locale.panel(lang, 'olmos')}</b>\n\n"
        f"🎒 {bot_locale.panel(lang, 'Zaxirangiz')}: 💡 <b>{inv.get('hints', 0)}</b> | 🔄 <b>{inv.get('rerolls', 0)}</b> | ⚡ <b>{inv.get('double', 0)}</b>\n\n"
        f"• <b>💡 {bot_locale.panel(lang, 'Maslahat') if lang != 'uz' else 'Sirli Maslahat'} ({HINT_COST} 💎):</b> {bot_locale.panel(lang, 'O‘yin vaqtida rolingiz bo‘yicha 1 ta sirli ip uchi.')}\n"
        f"• <b>🔄 {bot_locale.panel(lang, 'Rol almashtirish') if lang != 'uz' else 'Rolni almashtirish'} ({REROLL_COST} 💎):</b> {bot_locale.panel(lang, 'Navbat vaqtida rolingizni yangisiga almashtirish.')}\n"
        f"• <b>⚡ {bot_locale.panel(lang, '2x Mukofot')} ({DOUBLE_COST} 💎):</b> {bot_locale.panel(lang, 'Keyingi g‘alabadagi kubok va olmosni 2 barobar oshiradi.')}\n"
        f"• <b>👑 {bot_locale.panel(lang, 'Unvonlar')}:</b> {bot_locale.panel(lang, 'Profilingizda ko‘rinadigan maxsus maqom.')}"
    )


async def build_bonus_text(uid: int, lang: str = "uz") -> str:
    uid_str = str(uid)
    diamonds = stats_data["diamonds"].get(uid_str, 0)
    sub_done = uid_str in stats_data["sub_bonus_claimed"]
    sub_status = f"✅ {bot_locale.panel(lang, 'Olingan')}" if sub_done else f"🎁 {bot_locale.panel(lang, 'Mavjud')} (+{SUB_BONUS_DIAMONDS} 💎)"

    last_d = stats_data["last_daily"].get(uid_str, 0)
    rem = int(DAILY_COOLDOWN_SEC - (time.time() - last_d))
    if rem <= 0:
        daily_status = f"🎁 {bot_locale.panel(lang, 'Mavjud')} (+{DAILY_BONUS_DIAMONDS} 💎)"
    else:
        hrs = rem // 3600
        mins = (rem % 3600) // 60
        daily_status = f"⏳ {hrs}s {mins}m {bot_locale.panel(lang, 'qoldi')}"

    return (
        f"🎁 <b>{bot_locale.panel(lang, 'Bepul Olmos Markazi')}</b>\n"
        f"💎 {bot_locale.panel(lang, 'Sizning balansingiz') if lang != 'uz' else 'Balansingiz'}: <b>{diamonds} {bot_locale.panel(lang, 'olmos')}</b>\n\n"
        f"1. <b>{bot_locale.panel(lang, 'Kanal va guruhga a’zolik bonusi')}</b> (@menkimman1oyini & @menkimmanofficial): {sub_status}\n"
        f"2. <b>{bot_locale.panel(lang, 'Kunlik bonus (24 soatda 1 marta)')}:</b> {daily_status}"
    )


async def build_top_text(lang: str = "uz") -> str:
    all_uids = set(stats_data["trophies"].keys()) | set(stats_data["scores"].keys()) | set(stats_data["diamonds"].keys())
    ranked = sorted(
        all_uids,
        key=lambda u: (
            stats_data["trophies"].get(u, 0),
            stats_data["scores"].get(u, 0),
            stats_data["diamonds"].get(u, 0),
        ),
        reverse=True,
    )[:10]

    lines = []
    for idx, uid_str in enumerate(ranked):
        label = await resolve_display_name(uid_str)
        trophies = stats_data["trophies"].get(uid_str, 0)
        diamonds = stats_data["diamonds"].get(uid_str, 0)
        pts = stats_data["scores"].get(uid_str, 0)
        lines.append(f"{idx + 1}. {label} — <b>{trophies} 🏆</b> | {diamonds} 💎 | {pts} {bot_locale.panel(lang, 'ball')}")

    save_stats(stats_data)
    body = "\n".join(lines) if lines else bot_locale.panel(lang, "Hali reyting ma’lumotlari yo‘q.")
    return f"🏆 <b>{bot_locale.panel(lang, 'Reyting (TOP-10 — Kuboklar bo‘yicha)')}</b>\n\n{body}"


from night_drive import Arcade
drive_club = Arcade(bot, verify_telegram_init_data, ensure_player_eligibility)
dp.message.register(drive_club.command, Command("race"))


@dp.message(Command("start"))
async def cmd_start(message: Message):
    if message.chat.type in ("group","supergroup") and (message.text or "").split()[1:] == ["drive"]:
        await drive_club.command(message)
        return
    u = message.from_user
    record_user(u.id if u else None, u.full_name if u else None, u.username if u else None, started_bot=True)

    room_id = None
    if message.text:
        parts = message.text.strip().split(maxsplit=1)
        if len(parts) == 2 and parts[1].startswith("room_"):
            room_id = parts[1][5:].strip().upper()

    sub_ok = await check_channel_subscribed(u.id) if u else False
    sub_note = (
        "\n\n⚠️ <b>@menkimman1oyini</b> kanaliga hali obuna bo‘lmagansiz! O‘ynash uchun avval kanalga obuna bo‘ling."
        if not sub_ok else ""
    )
    lang = bot_locale.locale(stats_data, u.id if u else None, message.chat.type)
    if not sub_ok:
        sub_note = bot_locale.SUB.get(lang, sub_note)
    await message.answer(bot_locale.START.get(lang, START_TEXT) + sub_note, reply_markup=start_kb(room_id=room_id, lang=lang), parse_mode="HTML")


@dp.message(Command("help"))
async def cmd_help(message: Message):
    u = message.from_user
    record_user(u.id if u else None, u.full_name if u else None, u.username if u else None)
    lang = bot_locale.locale(stats_data, u.id if u else None, message.chat.type)
    await message.answer(bot_locale.guide(lang, GUIDE_TEXT, TURN_TIMEOUT, VOTE_TIMEOUT, MAX_MISSED_TURNS), parse_mode="HTML")


@dp.message(Command("profil"))
async def cmd_profil(message: Message):
    u = message.from_user
    lang = bot_locale.locale(stats_data, u.id if u else None, message.chat.type)
    if not u:
        return
    record_user(u.id, u.full_name, u.username)
    txt = await build_profil_text(u.id, lang)
    await message.answer(txt, parse_mode="HTML")


@dp.message(Command("shop"))
async def cmd_shop(message: Message):
    u = message.from_user
    lang = bot_locale.locale(stats_data, u.id if u else None, message.chat.type)
    if not u:
        return
    record_user(u.id, u.full_name, u.username)
    txt = await build_shop_text(u.id, lang)
    await message.answer(txt, reply_markup=shop_kb(lang), parse_mode="HTML")


@dp.message(Command("bonus"))
async def cmd_bonus(message: Message):
    u = message.from_user
    lang = bot_locale.locale(stats_data, u.id if u else None, message.chat.type)
    if not u:
        return
    record_user(u.id, u.full_name, u.username)
    txt = await build_bonus_text(u.id, lang)
    await message.answer(txt, reply_markup=bonus_kb(lang), parse_mode="HTML")


@dp.message(Command("top"))
async def cmd_top(message: Message):
    u = message.from_user
    lang = bot_locale.locale(stats_data, u.id if u else None, message.chat.type)
    record_user(u.id if u else None, u.full_name if u else None, u.username if u else None)
    txt = await build_top_text(lang)
    await message.answer(txt, parse_mode="HTML")


@dp.callback_query(F.data.startswith("menu:"))
async def on_menu_cb(callback: CallbackQuery):
    if not callback.message or not callback.from_user:
        return
    uid = callback.from_user.id
    lang = bot_locale.locale(stats_data, uid, callback.message.chat.type)
    record_user(uid, callback.from_user.full_name, callback.from_user.username)
    action = callback.data.split(":", 1)[1]

    if action == "start":
        lang = bot_locale.locale(stats_data, uid, callback.message.chat.type)
        await callback.message.edit_text(bot_locale.START.get(lang, START_TEXT), reply_markup=start_kb(lang=lang), parse_mode="HTML")
    elif action == "profil":
        txt = await build_profil_text(uid, lang)
        back_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ " + bot_locale.panel(lang, "Asosiy menyu"), callback_data="menu:start")]
        ])
        await callback.message.edit_text(txt, reply_markup=back_kb, parse_mode="HTML")
    elif action == "shop":
        txt = await build_shop_text(uid, lang)
        await callback.message.edit_text(txt, reply_markup=shop_kb(lang), parse_mode="HTML")
    elif action == "bonus":
        txt = await build_bonus_text(uid, lang)
        await callback.message.edit_text(txt, reply_markup=bonus_kb(lang), parse_mode="HTML")
    elif action == "top":
        txt = await build_top_text(lang)
        back_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ " + bot_locale.panel(lang, "Asosiy menyu"), callback_data="menu:start")]
        ])
        await callback.message.edit_text(txt, reply_markup=back_kb, parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("buy:"))
async def on_buy_cb(callback: CallbackQuery):
    lang = bot_locale.locale(stats_data, callback.from_user.id if callback.from_user else None, callback.message.chat.type if callback.message else None)
    if upgrade.root(stats_data).get("freeze"):
        await callback.answer(bot_locale.notice(lang, "freeze"), show_alert=True)
        return
    if not callback.message or not callback.from_user:
        return
    uid = callback.from_user.id
    lang = bot_locale.locale(stats_data, uid, callback.message.chat.type)
    uid_str = str(uid)
    record_user(uid, callback.from_user.full_name, callback.from_user.username)

    item = callback.data.split(":", 1)[1]
    diamonds = stats_data["diamonds"].get(uid_str, 0)
    inv = get_user_inv(uid_str)
    owned_titles = stats_data["titles"].setdefault(uid_str, [])

    if item == "hint":
        if diamonds < HINT_COST:
            await callback.answer(bot_locale.notice(lang, "funds", cost=HINT_COST), show_alert=True)
            return
        economy.commit(stats_data, uid, -HINT_COST, "hint", lambda: inv.__setitem__("hints", inv.get("hints", 0) + 1), save_stats)
        await callback.answer(bot_locale.notice(lang, "hint"))
    elif item == "reroll":
        if diamonds < REROLL_COST:
            await callback.answer(bot_locale.notice(lang, "funds", cost=REROLL_COST), show_alert=True)
            return
        economy.commit(stats_data, uid, -REROLL_COST, "reroll", lambda: inv.__setitem__("rerolls", inv.get("rerolls", 0) + 1), save_stats)
        await callback.answer(bot_locale.notice(lang, "reroll"))
    elif item == "double":
        if diamonds < DOUBLE_COST:
            await callback.answer(bot_locale.notice(lang, "funds", cost=DOUBLE_COST), show_alert=True)
            return
        economy.commit(stats_data, uid, -DOUBLE_COST, "double", lambda: inv.__setitem__("double", inv.get("double", 0) + 1), save_stats)
        await callback.answer(bot_locale.notice(lang, "double"))
    else:
        matched = next((t for t in TITLES_CATALOG if t[0] == item), None)
        if not matched:
            await callback.answer(bot_locale.notice(lang, "unknown"), show_alert=True)
            return
        t_key, t_label, t_price = matched
        if t_key in owned_titles:
            stats_data["active_title"][uid_str] = t_key
            save_stats(stats_data)
            await callback.answer(bot_locale.notice(lang, "activate", title=t_label))
        else:
            if diamonds < t_price:
                await callback.answer(bot_locale.notice(lang, "funds", cost=t_price), show_alert=True)
                return
            def grant_title():
                owned_titles.append(t_key)
                stats_data["active_title"][uid_str] = t_key
            economy.commit(stats_data, uid, -t_price, "title", grant_title, save_stats)
            await callback.answer(bot_locale.notice(lang, "title", title=t_label))

    txt = await build_shop_text(uid, lang)
    try:
        await callback.message.edit_text(txt, reply_markup=shop_kb(lang), parse_mode="HTML")
    except Exception:
        pass


@dp.callback_query(F.data.startswith("bonus:"))
async def on_bonus_cb(callback: CallbackQuery):
    lang = bot_locale.locale(stats_data, callback.from_user.id if callback.from_user else None, callback.message.chat.type if callback.message else None)
    if upgrade.root(stats_data).get("freeze"):
        await callback.answer(bot_locale.notice(lang, "freeze"), show_alert=True)
        return
    if not callback.message or not callback.from_user:
        return
    uid = callback.from_user.id
    lang = bot_locale.locale(stats_data, uid, callback.message.chat.type)
    uid_str = str(uid)
    record_user(uid, callback.from_user.full_name, callback.from_user.username)
    action = callback.data.split(":", 1)[1]

    if action == "check_sub":
        if uid_str in stats_data["sub_bonus_claimed"]:
            await callback.answer(bot_locale.notice(lang, "claimed"), show_alert=True)
            return

        ch_ok = await check_channel_subscribed(uid)
        gr_ok = False
        try:
            m_gr = await bot.get_chat_member(BONUS_GROUP_CHAT, uid)
            gr_ok = getattr(m_gr, "status", None) in ("member", "administrator", "creator")
        except Exception:
            gr_ok = False

        if not (ch_ok and gr_ok):
            await callback.answer(
                bot_locale.notice(lang, "membership"),
                show_alert=True
            )
            return

        if upgrade.root(stats_data).get("freeze") or uid_str in stats_data["sub_bonus_claimed"]:
            await callback.answer(bot_locale.notice(lang, "unavailable"), show_alert=True)
            return
        economy.commit(stats_data, uid, SUB_BONUS_DIAMONDS, "subscription_bonus", lambda: stats_data["sub_bonus_claimed"].append(uid_str), save_stats)
        await callback.answer(bot_locale.notice(lang, "sub", amount=SUB_BONUS_DIAMONDS), show_alert=True)

    elif action == "daily":
        last_d = stats_data["last_daily"].get(uid_str, 0)
        rem = int(DAILY_COOLDOWN_SEC - (time.time() - last_d))
        if rem > 0:
            hrs = rem // 3600
            mins = (rem % 3600) // 60
            await callback.answer(bot_locale.notice(lang, "wait", hrs=hrs, mins=mins), show_alert=True)
            return

        economy.commit(stats_data, uid, DAILY_BONUS_DIAMONDS, "daily_bonus", lambda: stats_data["last_daily"].__setitem__(uid_str, time.time()), save_stats)
        await callback.answer(bot_locale.notice(lang, "daily", amount=DAILY_BONUS_DIAMONDS), show_alert=True)

    txt = await build_bonus_text(uid, lang)
    try:
        await callback.message.edit_text(txt, reply_markup=bonus_kb(lang), parse_mode="HTML")
    except Exception:
        pass


@dp.callback_query(F.data == "use_hint")
async def on_use_hint(callback: CallbackQuery):
    if not callback.message or not callback.from_user:
        return
    uid = callback.from_user.id
    uid_str = str(uid)
    inv = get_user_inv(uid_str)
    if inv.get("hints", 0) <= 0:
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "no_hint"), show_alert=True)
        return

    target_game = None
    for g in games.values():
        if g.get("status") == "playing" and uid in g.get("players", {}):
            target_game = g
            break

    if not target_game:
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "no_game"), show_alert=True)
        return

    p = target_game["players"][uid]
    if p.get("hint_used") or is_player_out(p):
        return await callback.answer("Maslahat qayta olinmaydi",show_alert=True)
    p["hint_used"]=True
    pool_title = MODE_POOLS.get(target_game.get("mode", "random"), ("🎲 Asosiy o‘yin (Random)", ROLES))[0]
    hint_txt = get_role_hint(p["role"], p["desc"], pool_title)

    inv["hints"] -= 1
    save_stats(stats_data)

    new_text = f"{callback.message.html_text}\n\n💡 <b>Sirli maslahat:</b> {hint_txt}"
    p_kb = private_turn_kb(uid)
    try:
        await callback.message.edit_text(
            new_text,
            reply_markup=p_kb if p_kb.inline_keyboard else None,
            parse_mode="HTML"
        )
    except Exception:
        await callback.message.answer(f"💡 <b>Sirli maslahat:</b> {hint_txt}", parse_mode="HTML")
    await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "hint_shown"))


@dp.callback_query(F.data == "use_reroll")
async def on_use_reroll(callback: CallbackQuery):
    if not callback.message or not callback.from_user:
        return
    uid = callback.from_user.id
    uid_str = str(uid)
    inv = get_user_inv(uid_str)
    if inv.get("rerolls", 0) <= 0:
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "no_reroll"), show_alert=True)
        return

    target_chat_id = None
    target_game = None
    for cid, g in games.items():
        if g.get("status") == "playing" and uid in g.get("players", {}):
            target_chat_id = cid
            target_game = g
            break

    if not target_game or target_chat_id is None:
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "no_game"), show_alert=True)
        return

    p = target_game["players"][uid]
    if target_game.get("phase","").startswith("voting") or is_player_out(p):
        return await callback.answer("Hozir rolni almashtirib bo‘lmaydi",show_alert=True)
    pool = target_game.get("pool") or MODE_POOLS.get(target_game.get("mode", "random"), ("🎲 Asosiy o‘yin (Random)", ROLES))[1]
    used_roles = {pl.get("role") for pl in target_game["players"].values() if pl.get("role")}
    if p.get("gender") == "female":
        cands = [r for r in pool if r[2] != "sport" and r[0] not in used_roles]

    else:
        cands = [r for r in pool if r[0] not in used_roles]
    if not cands:
        return await callback.answer("Boshqa mos rol qolmadi",show_alert=True)

    new_role, new_desc, _ = random.choice(cands)
    p["role"] = new_role
    p["desc"] = new_desc
    p["hint_used"]=False
    inv["rerolls"] -= 1
    save_stats(stats_data)

    safe_title = target_game.get("chat_title") or "Guruh"
    for oid, op in target_game["players"].items():
        if oid != uid:
            try:
                await bot.send_message(
                    oid,
                    bot_locale.game_message(stats_data, oid, "changed", group=esc(safe_title), name=esc(p['name']), role=esc(new_role), desc=esc(new_desc)),
                    parse_mode="HTML"
                )
            except Exception:
                pass

    p_kb = private_turn_kb(uid)
    try:
        await callback.message.edit_reply_markup(reply_markup=p_kb if p_kb.inline_keyboard else None)
    except Exception:
        pass
    await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "rerolled"))


@dp.message(Command("stats"))
async def cmd_stats(message: Message):
    if not message.from_user or message.from_user.id != OWNER_ID:
        return
    active_games = sum(g.get("status") in ("lobby", "playing") for g in games.values()) + sum(r.get("status") in ("lobby", "playing") for r in rooms.values())
    total_users = len(stats_data["users"])
    total_groups = len(stats_data["groups"])
    top_scores = sorted(stats_data["scores"].items(), key=lambda x: x[1], reverse=True)[:10]

    lines = []
    for idx, (uid_str, pts) in enumerate(top_scores):
        label = await resolve_display_name(uid_str)
        lines.append(f"{idx + 1}. {label} — <b>{pts}</b> ball")

    save_stats(stats_data)
    top_text = "\n".join(lines) if lines else "Hali ballar yo‘q"
    await message.answer(
        f"📊 <b>Umumiy statistika</b>\n\n"
        f"👤 Foydalanuvchilar: <b>{total_users}</b>\n"
        f"👥 Guruhlar: <b>{total_groups}</b>\n"
        f"🎮 Faol o‘yinlar / xonalar: <b>{active_games}</b>\n\n"
        f"🏅 <b>Umumiy ballar:</b>\n{top_text}",
        parse_mode="HTML"
    )


@dp.message(Command("groupstat"))
async def cmd_groupstat(message: Message):
    if message.chat.type not in ("group", "supergroup"):
        await message.answer("Bu buyruq faqat guruhlarda ishlaydi.", parse_mode="HTML")
        return

    u = message.from_user
    if u:
        upsert_profile(u.id, u.full_name, u.username)

    record_group(message.chat.id)
    migrate_legacy_scores_to_group(message.chat.id)

    cid_str = str(message.chat.id)
    g_scores = stats_data.get("group_scores", {}).get(cid_str, {})
    sorted_scores = sorted(g_scores.items(), key=lambda x: x[1], reverse=True)[:10]

    lines = []
    for idx, (uid_str, pts) in enumerate(sorted_scores):
        label = await resolve_display_name(uid_str)
        lines.append(f"{idx + 1}. {label} — <b>{pts}</b> ball")

    save_stats(stats_data)
    body = "\n".join(lines) if lines else "Bu guruhda hali ballar yo‘q."
    title = esc(message.chat.title or "Guruh")
    await message.answer(
        f"🏆 <b>{title} — guruh statistikasi</b>\n\n{body}",
        parse_mode="HTML"
    )


@dp.message(Command("perstat"))
async def cmd_perstat(message: Message):
    if message.chat.type != "private":
        await message.answer("Shaxsiy statistikani ko‘rish uchun botning shaxsiy chatida /perstat yuboring.", parse_mode="HTML")
        return

    u = message.from_user
    if not u:
        return

    record_user(u.id, u.full_name, u.username)
    uid_str = str(u.id)
    total_pts = stats_data.get("scores", {}).get(uid_str, 0)
    trophies = stats_data.get("trophies", {}).get(uid_str, 0)
    diamonds = stats_data.get("diamonds", {}).get(uid_str, 0)
    label = await resolve_display_name(uid_str)

    group_lines = []
    for cid_str, g_map in stats_data.get("group_scores", {}).items():
        g_pts = g_map.get(uid_str, 0)
        if g_pts > 0:
            g_title = "Guruh"
            game_obj = games.get(int(cid_str)) if cid_str.lstrip("-").isdigit() else None
            if game_obj and game_obj.get("chat_title"):
                g_title = game_obj["chat_title"]
            else:
                try:
                    c_info = await bot.get_chat(int(cid_str))
                    if getattr(c_info, "title", None):
                        g_title = c_info.title
                except Exception:
                    pass
            group_lines.append(f"• <b>{esc(g_title)}</b>: <b>{g_pts}</b> ball")

    save_stats(stats_data)
    groups_block = "\n\n📌 <b>Guruhlar bo‘yicha:</b>\n" + "\n".join(group_lines) if group_lines else ""

    await message.answer(
        f"👤 <b>Shaxsiy statistika</b>\n\n"
        f"{label}\n"
        f"🏆 Kuboklar: <b>{trophies}</b> | 💎 Olmoslar: <b>{diamonds}</b>\n"
        f"🏅 Jami ball: <b>{total_pts}</b>{groups_block}",
        parse_mode="HTML"
    )


@dp.message(Command("continue"))
async def cmd_continue(message: Message):
    if message.chat.type not in ("group", "supergroup"):
        return
    if not await is_group_admin(message.chat.id, message.from_user.id if message.from_user else None):
        return

    ok, info = await trigger_continue(message.chat.id, message.chat.title or "Guruh")
    await message.answer(f"▶️ {info}", parse_mode="HTML" if ok else None)


@dp.callback_query(F.data == "admin_continue")
async def on_admin_continue(callback: CallbackQuery):
    if not callback.message:
        return
    chat_id = callback.message.chat.id
    if not await is_group_admin(chat_id, callback.from_user.id if callback.from_user else None):
        await callback.answer("Faqat guruh adminlari bosa oladi!", show_alert=True)
        return

    ok, info = await trigger_continue(chat_id, callback.message.chat.title or "Guruh")
    if ok:
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass
    await callback.answer(info, show_alert=not ok)


@dp.message(Command("newgame"))
async def cmd_newgame(message: Message):
    if message.chat.type not in ("group", "supergroup"):
        app_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎮 Mini Appni ochish", web_app=WebAppInfo(url=WEBAPP_URL))]
        ])
        await message.answer(
            "Mini App orqali darhol xona yaratish uchun tugmani bosing yoki guruhda /newgame yuboring:\n\n" + GUIDE_TEXT,
            reply_markup=app_kb,
            parse_mode="HTML",
        )
        return

    if not await is_group_admin(message.chat.id, message.from_user.id if message.from_user else None):
        return

    if not await check_bot_in_group(message.chat.id):
        await message.answer("⚠️ O‘yinni boshlash uchun avval bot ushbu guruhda bo‘lishi kerak.", parse_mode="HTML")
        return

    record_group(message.chat.id)
    u = message.from_user
    record_user(u.id if u else None, u.full_name if u else None, u.username if u else None)

    old = games.pop(message.chat.id, None)
    if old:
        cancel_timer(old)

    await message.answer(
        "🎮 <b>Qayerda o‘ynamoqchisiz?</b>\n\n"
        "• <b>Guruhning o‘zida o‘ynash</b> — savol-javob va ovoz berish bevosita guruh chatida boradi.\n"
        "• <b>Mini App’da o‘ynash</b> — hamma bitta umumiy xonaga o‘tib, Mini App ichida o‘ynaydi.",
        reply_markup=newgame_choice_kb(),
        parse_mode="HTML",
    )


@dp.callback_query(F.data == "ng_choice:group")
async def on_ng_choice_group(callback: CallbackQuery):
    if upgrade.root(stats_data).get("maintenance"):
        await callback.answer("Texnik tanaffus", show_alert=True)
        return
    if not callback.message or not callback.from_user:
        return
    chat_id = callback.message.chat.id
    if not await is_group_admin(chat_id, callback.from_user.id):
        await callback.answer("Faqat guruh adminlari tanlay oladi!", show_alert=True)
        return

    if not await check_bot_in_group(chat_id):
        await callback.answer("Bot ushbu guruhda bo‘lishi shart!", show_alert=True)
        return

    old = games.pop(chat_id, None)
    if old:
        cancel_timer(old)

    games[chat_id] = {
        "status": "selecting_mode",
        "mode": "random",
        "chat_title": callback.message.chat.title or "Guruh",
        "players": {},
        "order": [],
        "turn_idx": 0,
        "turn_seq": 0,
        "guessed_count": 0,
        "phase": "waiting_question",
        "current_question": None,
        "guess_text": None,
        "votes": {},
        "poll_msg_id": None,
        "turn_msg_id": None,
        "timer_task": None,
    }
    await callback.message.edit_text(
        "🎲 <b>Guruhda o‘ynash uchun rejimni tanlang:</b>",
        reply_markup=mode_select_kb(),
        parse_mode="HTML",
    )
    await callback.answer()


@dp.callback_query(F.data == "ng_choice:webapp")
async def on_ng_choice_webapp(callback: CallbackQuery):
    if upgrade.root(stats_data).get("maintenance"):
        await callback.answer("Texnik tanaffus", show_alert=True)
        return
    if not callback.message or not callback.from_user:
        return
    chat_id = callback.message.chat.id
    user = callback.from_user
    if not await is_group_admin(chat_id, user.id):
        await callback.answer("Faqat guruh adminlari tanlay oladi!", show_alert=True)
        return

    record_user(user.id, user.full_name, user.username)
    record_group(chat_id)

    old = games.pop(chat_id, None)
    if old:
        cancel_timer(old)

    await callback.message.edit_text(
        "🎭 <b>Mini App o‘yini uchun rejimni tanlang:</b>\n\n"
        "Tanlangan rejim barcha xona ishtirokchilariga qo‘llanadi.",
        reply_markup=mode_select_kb("webapp_mode"),
        parse_mode="HTML",
    )
    await callback.answer()


async def ask_creator_gender(callback: CallbackQuery, mode: str):
    user = callback.from_user
    if active_room(user.id):
        return await callback.answer("Avval faol xonadan chiqing", show_alert=True)
    prefix = f"web_gender:{user.id}:{mode}:"
    keys = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="👨 O‘g‘il bola", callback_data=prefix+"male"),
        InlineKeyboardButton(text="👩 Qiz bola", callback_data=prefix+"female"),
    ]])
    await callback.message.edit_text(
        f"🎭 {esc(MODE_POOLS[mode][0])}\n{mention(user.id,user.full_name)}, xonani yaratish uchun jinsingizni tanlang.",
        reply_markup=keys, parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("web_gender:"))
async def on_creator_gender(callback: CallbackQuery):
    if not callback.message or not callback.from_user:
        return
    parts = callback.data.split(":")
    if len(parts)!=4 or parts[2] not in MODE_POOLS or parts[3] not in ("male","female"):
        return await callback.answer("Tanlov xato",show_alert=True)
    if parts[1]!=str(callback.from_user.id) or not await is_group_admin(callback.message.chat.id,callback.from_user.id):
        return await callback.answer("Faqat rejimni tanlagan admin javob bera oladi",show_alert=True)
    await create_group_webapp_room_message(callback,parts[2],parts[3])


async def create_group_webapp_room_message(callback: CallbackQuery, mode: str, gender: str):
    if upgrade.root(stats_data).get("maintenance"):
        await callback.answer("Texnik tanaffus", show_alert=True)
        return
    if not callback.message or not callback.from_user:
        return
    chat_id = callback.message.chat.id
    user = callback.from_user
    group_title = callback.message.chat.title or "Guruh"
    if active_room(user.id):
        await callback.answer("Avval faol xonadan chiqing",show_alert=True)
        return
    room_id = create_group_webapp_room(
        creator_uid=user.id,
        creator_name=user.full_name,
        creator_username=user.username or "",
        group_id=chat_id,
        group_title=group_title,
        mode=mode, gender=gender,
    )
    await callback.answer("Xona yaratildi!")
    app_url = webapp_url_with_params(room_id=room_id, group_id=chat_id)
    me = await bot.get_me()
    bot_username = me.username or ""
    startapp_url = f"https://t.me/{bot_username}?startapp=room_{room_id}" if bot_username else app_url
    share_text = urllib.parse.quote(f"🎮 Men Kimman? o‘yiniga qo‘shiling! Xona kodi: {room_id}")
    share_url = f"https://t.me/share/url?url={urllib.parse.quote(startapp_url)}&text={share_text}"
    mode_title = MODE_POOLS.get(mode, ("🎲 Asosiy o‘yin (Random)", ROLES))[0]
    go_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"🚀 Mini App’ga o‘tish (#{room_id})", url=startapp_url)],
        [InlineKeyboardButton(text="📤 Taklif qilish", url=share_url)],
    ])
    await callback.message.edit_text(
        f"🚀 <b>Mini App xonasi tayyor!</b>\n\n"
        f"🏠 Xona kodi: <code>{esc(room_id)}</code>\n"
        f"🎭 O‘yin turi: <b>{esc(mode_title)}</b>\n"
        f"👤 Xona yaratuvchisi: {mention(user.id, user.full_name)}\n\n"
        "Hamma taklif havolasi orqali aynan shu xonaga qo‘shilsin.",
        reply_markup=go_kb,
        parse_mode="HTML",
    )


@dp.callback_query(F.data.startswith("webapp_mode:"))
async def on_webapp_mode(callback: CallbackQuery):
    if not callback.message or not callback.from_user:
        return
    if not await is_group_admin(callback.message.chat.id, callback.from_user.id):
        await callback.answer("Faqat guruh adminlari tanlay oladi!", show_alert=True)
        return
    mode = callback.data.split(":", 1)[1]
    if mode == "reallife":
        await callback.message.edit_text(
            "🤝 <b>Real hayot rejimi uchun mavzuni tanlang:</b>",
            reply_markup=reallife_pool_kb("webapp_pool"),
            parse_mode="HTML",
        )
        await callback.answer()
        return
    if mode not in MODE_POOLS:
        await callback.answer("Noto‘g‘ri o‘yin turi.", show_alert=True)
        return
    await ask_creator_gender(callback, mode)


@dp.callback_query(F.data.startswith("webapp_pool:"))
async def on_webapp_pool(callback: CallbackQuery):
    if not callback.message or not callback.from_user:
        return
    if not await is_group_admin(callback.message.chat.id, callback.from_user.id):
        await callback.answer("Faqat guruh adminlari tanlay oladi!", show_alert=True)
        return
    mode = callback.data.split(":", 1)[1]
    if mode not in MODE_POOLS:
        await callback.answer("Noto‘g‘ri mavzu.", show_alert=True)
        return
    await ask_creator_gender(callback, mode)


@dp.callback_query(F.data.startswith("select_mode:"))
async def on_select_mode(callback: CallbackQuery):
    if upgrade.root(stats_data).get("maintenance"):
        await callback.answer("Texnik tanaffus", show_alert=True)
        return
    if not callback.message:
        return
    chat_id = callback.message.chat.id
    if not await is_group_admin(chat_id, callback.from_user.id if callback.from_user else None):
        await callback.answer("Faqat guruh adminlari tanlay oladi!", show_alert=True)
        return

    game = games.get(chat_id)
    if not game or game["status"] != "selecting_mode":
        await callback.answer("Bu menyu faol emas.", show_alert=True)
        return

    mode = callback.data.split(":", 1)[1]
    me = await bot.get_me()

    if mode == "reallife":
        games.pop(chat_id, None)
        uid = callback.from_user.id
        offline_sessions[uid] = {
            "step": "choosing_pool",
            "pool_key": "random",
            "names": [],
        }
        try:
            await bot.send_message(
                uid,
                "🤝 <b>Real hayotda o‘ynash rejimi</b>\n\n"
                "Guruhda navbat va taymersiz, yonma-yon o‘tirib jonli o‘ynash uchun "
                "avval rollar bazasini tanlang:",
                reply_markup=reallife_pool_kb(),
                parse_mode="HTML"
            )
            await callback.message.edit_text(
                f"🤝 <b>Real hayotda o‘ynash rejimi</b>\n"
                f"Boshqaruv shaxsiy xabarga (@{esc(me.username)}) yuborildi — guruhda navbat va taymer yoqilmaydi.",
                parse_mode="HTML"
            )
        except Exception:
            offline_sessions.pop(uid, None)
            await callback.answer("Avval botga shaxsiy chatda /start bosing!", show_alert=True)
            return
        await callback.answer("Shaxsiy xabarni tekshiring!")
        return

    mode_title = MODE_POOLS[mode][0]
    pool = role_editor.effective(MODE_POOLS, stats_data, mode)
    goal_line = get_mode_goal(mode)
    game["mode"] = mode
    game["pool"] = pool
    game["status"] = "lobby"
    game["deadline"] = time.time() + 300
    game["timer_task"] = asyncio.create_task(group_lobby_timer(chat_id, game))

    await callback.message.edit_text(
        f"🎭 <b>«Men kimman?» (@{esc(me.username)}) — yangi o‘yin ochildi!</b>\n"
        f"📂 Rejim: <b>{esc(mode_title)}</b>\n"
        f"🎯 <i>Maqsad:</i> {esc(goal_line)}\n\n"
        "1. Avval botga shaxsiy chatda /start bosing va @menkimman1oyini kanaliga obuna bo‘ling.\n"
        "2. Pastdagi tugmalardan o‘zingizga mosini bosib qo‘shiling.\n"
        "3. Kamida 2 kishi bo‘lgach /startgame yuboring. 5 daqiqada avtomatik boshlanadi; 2 tadan kam bo‘lsa bekor qilinadi.",
        reply_markup=join_kb(),
        parse_mode="HTML"
    )
    await callback.answer(f"{mode_title} tanlandi!")


@dp.callback_query(F.data.startswith("rl_pool:"))
async def on_rl_pool(callback: CallbackQuery):
    if upgrade.root(stats_data).get("maintenance"):
        await callback.answer("Texnik tanaffus", show_alert=True)
        return
    uid = callback.from_user.id
    sess = offline_sessions.get(uid)
    if not sess:
        await callback.answer("Sessiya topilmadi. Guruhda /newgame bosing.", show_alert=True)
        return

    pool_key = callback.data.split(":", 1)[1]
    title, _ = MODE_POOLS.get(pool_key, ("🎲 Asosiy o‘yin (Random)", ROLES))
    sess["pool_key"] = pool_key
    sess["step"] = "entering_names"
    sess["names"] = []

    await callback.answer(f"{title} tanlandi!")
    await callback.message.edit_text(
        f"🤝 <b>Real hayotda o‘ynash</b> — <b>{esc(title)}</b>\n\n"
        "Endi o‘yinchilarning ismlarini yuboring (kamida 2 kishi).\n"
        "Har bir ismni alohida xabarda yoki vergul / yangi qator bilan yozishingiz mumkin.\n"
        "Tayyor bo‘lgach <code>/tarqat</code> deb yozing.",
        parse_mode="HTML"
    )


@dp.message(Command("tarqat"), F.chat.type == "private")
async def cmd_rl_distribute(message: Message):
    uid = message.from_user.id
    sess = offline_sessions.get(uid)
    if not sess or sess.get("step") != "entering_names":
        return

    names = sess.get("names", [])
    if len(names) < 2:
        await message.answer("Kamida 2 ta o‘yinchi ismini yuboring.")
        return

    pool_key = sess.get("pool_key", "random")
    title = MODE_POOLS[pool_key][0]
    pool = role_editor.effective(MODE_POOLS, stats_data, pool_key)
    available = list(pool)
    random.shuffle(available)

    if len(available) < len(names):
        await message.answer("Tanlangan bazada o‘yinchilar soniga yetarli rol topilmadi.")
        return

    assigned = []
    for idx, pname in enumerate(names):
        role, desc, _ = available[idx]
        assigned.append((pname, role, desc))

    blocks = []
    for i, (viewer_name, _, _) in enumerate(assigned):
        others = []
        for j, (other_name, r_name, r_desc) in enumerate(assigned):
            if i != j:
                others.append(
                    f"  • <b>{esc(other_name)}</b> — <b>{esc(r_name)}</b>\n"
                    f"    <i>{esc(r_desc)}</i>"
                )
        blocks.append(
            f"👤 <b>{esc(viewer_name)}</b> uchun (o‘z rolini ko‘rmaydi):\n" + "\n".join(others)
        )

    offline_sessions.pop(uid, None)
    await message.answer(
        f"🎲 <b>Rollar tayyor!</b> ({esc(title)})\n"
        "Har bir ishtirokchiga o‘zidan boshqa barchaning roli ko‘rsatildi:\n\n" + "\n\n".join(blocks),
        parse_mode="HTML"
    )


@dp.callback_query(F.data.startswith("join_game:"))
async def on_join(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    user = callback.from_user
    record_user(user.id, user.full_name, user.username)
    gender = callback.data.split(":",1)[1]
    if gender not in ("male","female"):
        return await callback.answer("Jinsingizni tanlang", show_alert=True)
    game = games.get(chat_id)

    if not game or game["status"] != "lobby":
        await callback.answer("Faol lobbi yo‘q.", show_alert=True)
        return

    if not await check_bot_in_group(chat_id):
        await callback.answer("Bot ushbu guruhda bo‘lishi shart!", show_alert=True)
        return

    if not has_started_bot(user.id):
        await callback.answer("Avval botga shaxsiy chatda /start bosing!", show_alert=True)
        return

    if not await check_channel_subscribed(user.id):
        await callback.answer("Avval @menkimman1oyini kanaliga obuna bo‘ling!", show_alert=True)
        return

    if games.get(chat_id) is not game or game.get("status") != "lobby":
        return await callback.answer("Lobbi yopildi.",show_alert=True)
    changing = user.id in game["players"]
    if changing:
        if game["players"][user.id]["gender"] == gender:
            return await callback.answer("Siz allaqachon o‘yindasiz!")
        game["players"][user.id]["gender"] = gender
    else:
        try:
            await bot.send_message(
                user.id,
                bot_locale.game_message(stats_data, user.id, "joined", group=esc(callback.message.chat.title or 'Guruh')),
                parse_mode="HTML"
            )
        except Exception:
            await callback.answer("Avval botga shaxsiy chatda /start bosing!", show_alert=True)
            return

        if games.get(chat_id) is not game or game.get("status") != "lobby":
            await callback.answer("Lobbi yopildi.", show_alert=True)
            return
        if user.id in game["players"]:
            await callback.answer("Siz allaqachon o‘yindasiz!")
            return
        game["players"][user.id] = {
            "name": user.full_name,
            "username": user.username or "",
            "gender": gender,
            "role": "",
            "desc": "",
            "guessed": False,
            "eliminated": False,
            "missed_turns": 0,
            "points": 0,
            "trophies_delta": 0,
            "diamonds_delta": 0,
            "settled": False,
        }
    names = "\n".join(
        f"• {esc(p['name'])} ({'👨' if p['gender'] == 'male' else '👩'})"
        for p in game["players"].values()
    )
    mode_key = game.get("mode", "random")
    mode_title = MODE_POOLS.get(mode_key, ("🎲 Asosiy o‘yin (Random)", ROLES))[0]
    goal_line = get_mode_goal(mode_key)
    await callback.message.edit_text(
        f"🎭 <b>«Men kimman?» lobbisi</b> ({esc(mode_title)})\n"
        f"🎯 <i>Maqsad:</i> {esc(goal_line)}\n\n"
        f"Ishtirokchilar ({len(game['players'])}):\n{names}\n\n"
        f"Boshlash uchun /startgame bosing. 5 daqiqada avtomatik boshlanadi.",
        reply_markup=join_kb(),
        parse_mode="HTML"
    )
    await callback.answer("Tanlov yangilandi!" if changing else "Qo‘shildingiz!")


@dp.message(Command("startgame"))
async def cmd_startgame(message: Message):
    if message.chat.type not in ("group", "supergroup"):
        return
    if not await is_group_admin(message.chat.id, message.from_user.id if message.from_user else None):
        return

    chat_id = message.chat.id
    game = games.get(chat_id)
    if not game or game["status"] != "lobby":
        return

    if not await check_bot_in_group(chat_id):
        await message.answer("⚠️ Bot ushbu guruhda bo‘lishi kerak.")
        return

    if len(game["players"]) < 2:
        await message.answer("Kamida 2 o‘yinchi kerak.")
        return

    await start_group_game(chat_id, game)


async def group_lobby_timer(chat_id: int, game: dict):
    try:
        await asyncio.sleep(recovery.remaining(game.get("deadline"), 300))
    except asyncio.CancelledError:
        return
    if games.get(chat_id) is not game or game.get("status") != "lobby":
        return
    if len(game["players"]) < 2:
        games.pop(chat_id, None)
        await bot.send_message(chat_id, "⛔ 5 daqiqada kamida 2 o‘yinchi yig‘ilmadi. O‘yin bekor qilindi.")
        return
    await start_group_game(chat_id, game)


async def start_group_game(chat_id: int, game: dict):
    if games.get(chat_id) is not game or game.get("status") != "lobby" or len(game["players"]) < 2:
        return
    game.setdefault("reward_match_id", uuid.uuid4().hex)
    cancel_timer(game)
    record_group(chat_id)
    migrate_legacy_scores_to_group(chat_id)
    safe_title = game.get("chat_title") or "Guruh"
    game["chat_title"] = safe_title

    pool = game.get("pool") or MODE_POOLS.get(game.get("mode", "random"), ("🎲 Asosiy o‘yin (Random)", ROLES))[1]

    pids = list(game["players"].keys())
    random.shuffle(pids)

    used_roles = set()
    sorted_pids = sorted(pids, key=lambda u: 0 if game["players"][u]["gender"] == "female" else 1)

    for uid in sorted_pids:
        gender = game["players"][uid]["gender"]
        if gender == "female":
            candidate_pool = [r for r in pool if r[2] != "sport" and r[0] not in used_roles]
            if not candidate_pool:
                candidate_pool = [r for r in pool if r[0] not in used_roles]
        else:
            candidate_pool = [r for r in pool if r[0] not in used_roles]

        role, desc, _ = random.choice(candidate_pool)
        used_roles.add(role)
        game["players"][uid]["role"] = role
        game["players"][uid]["desc"] = desc
        game["players"][uid]["eliminated"] = False
        game["players"][uid]["missed_turns"] = 0

    game["order"] = pids
    game["turn_idx"] = 0
    game["guessed_count"] = 0
    game["status"] = "playing"

    for target_uid in pids:
        others_lines = []
        for oid in pids:
            if oid != target_uid:
                op = game["players"][oid]
                others_lines.append(
                    f"👤 <b>{esc(op['name'])}</b> — <b>{esc(op['role'])}</b>\n"
                    f"   <i>{esc(op['desc'])}</i>"
                )
        others_text = "\n\n".join(others_lines)

        try:
            await bot.send_message(
                target_uid,
                bot_locale.game_message(stats_data, target_uid, "roles", group=esc(safe_title), others=others_text),
                parse_mode="HTML"
            )
        except Exception:
            pass

    order_text = "\n".join(
        f"{idx + 1}. {esc(game['players'][uid]['name'])}"
        for idx, uid in enumerate(pids)
    )
    await bot.send_message(chat_id, 
        f"🚀 <b>O‘yin boshlandi!</b> Rollar shaxsiy xabarda yuborildi.\n\n"
        f"📋 <b>Navbat tartibi:</b>\n{order_text}",
        parse_mode="HTML"
    )
    await next_turn(chat_id, safe_title)


@dp.message(Command("endgame"))
async def cmd_endgame(message: Message):
    if message.chat.type in ("group", "supergroup"):
        if not await is_group_admin(message.chat.id, message.from_user.id if message.from_user else None):
            return

    game = games.pop(message.chat.id, None)
    if not game:
        await message.answer("Hozir bu guruhda faol o‘yin yo‘q.")
        return

    cancel_timer(game)
    for uid in game.get("players", {}):
        pending_guess.pop(uid, None)

    if game["players"] and game["status"] == "playing":
        summary = format_summary(game["players"])
        await message.answer(
            f"🛑 <b>O‘yin yakunlandi!</b>\n\nNatijalar:\n\n{summary}",
            parse_mode="HTML"
        )
    else:
        await message.answer("🛑 <b>O‘yin lobbisi bekor qilindi.</b>", parse_mode="HTML")


@dp.callback_query(F.data == "found_answer")
async def on_found_answer(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    game = games.get(chat_id)
    if not game or game["status"] != "playing" or game["phase"] != "waiting_question":
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "inactive"), show_alert=True)
        return

    uid = callback.from_user.id
    if uid != current_player_id(game):
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "not_turn"), show_alert=True)
        return

    upsert_profile(uid, callback.from_user.full_name, callback.from_user.username)
    game["players"][uid]["missed_turns"] = 0
    pending_guess[uid] = chat_id
    await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "guess_prompt"))
    try:
        await bot.send_message(
            uid,
            bot_locale.game_message(stats_data, uid, "guess"),
            parse_mode="HTML"
        )
    except Exception:
        await callback.message.answer(
            f"⚠️ {mention(uid, game['players'][uid]['name'])}, avval botga shaxsiy chatda /start bosing!",
            parse_mode="HTML"
        )


@dp.message(F.chat.type == "private", F.text)
async def on_private_text(message: Message):
    if message.text.startswith("/"):
        return

    uid = message.from_user.id
    upsert_profile(uid, message.from_user.full_name, message.from_user.username)

    sess = offline_sessions.get(uid)
    if sess and sess.get("step") == "entering_names":
        raw_parts = [
            part.strip()
            for line in message.text.splitlines()
            for part in line.split(",")
            if part.strip()
        ]
        if raw_parts:
            sess["names"].extend(raw_parts)
            joined = "\n".join(f"{i + 1}. {esc(n)}" for i, n in enumerate(sess["names"]))
            await message.answer(
                f"✅ Qo‘shildi! Hozirgi o‘yinchilar ({len(sess['names'])}):\n{joined}\n\n"
                "Yana ism yuboring yoki rollarni tarqatish uchun <code>/tarqat</code> yuboring.",
                parse_mode="HTML"
            )
        return

    chat_id = pending_guess.get(uid)
    if not chat_id:
        return

    game = games.get(chat_id)
    if not game or game["status"] != "playing" or game["phase"] != "waiting_question":
        pending_guess.pop(uid, None)
        return

    if uid != current_player_id(game):
        pending_guess.pop(uid, None)
        return

    pending_guess.pop(uid, None)
    cancel_timer(game)
    game["players"][uid]["missed_turns"] = 0

    guess_text = message.text.strip()
    game["guess_text"] = guess_text
    game["phase"] = "voting_guess"
    game["votes"] = {}
    turn_seq = game["turn_seq"]

    player_name = game["players"][uid]["name"]
    poll_msg = await bot.send_message(
        chat_id,
        f"💡 {mention(uid, player_name)} javobni topdim dedi!\n"
        f"Taxmini: <b>{esc(guess_text)}</b>\n\n"
        f"Guruhdagilar ovoz bering (⏳ {VOTE_TIMEOUT}s): topdimi yoki topmadimi?",
        reply_markup=guessed_vote_kb(0, 0),
        parse_mode="HTML"
    )
    game["poll_msg_id"] = poll_msg.message_id
    await message.answer(bot_locale.game_alert(stats_data, uid, "guess_sent"))
    game["deadline"] = time.time() + VOTE_TIMEOUT
    game["timer_task"] = asyncio.create_task(
        vote_timer(chat_id, game.get("chat_title") or "Guruh", turn_seq)
    )


@dp.message(F.chat.type.in_({"group", "supergroup"}), F.text)
async def on_group_question(message: Message):
    if message.text.startswith("/"):
        return

    chat_id = message.chat.id
    game = games.get(chat_id)
    if not game or game["status"] != "playing" or game["phase"] != "waiting_question":
        return

    uid = message.from_user.id
    if uid != current_player_id(game):
        return

    replied_msg = message.reply_to_message
    expected_turn_msg_id = game.get("turn_msg_id")
    if not replied_msg or not expected_turn_msg_id or replied_msg.message_id != expected_turn_msg_id:
        return

    upsert_profile(uid, message.from_user.full_name, message.from_user.username)
    pending_guess.pop(uid, None)
    cancel_timer(game)
    game["players"][uid]["missed_turns"] = 0

    game["phase"] = "voting_question"
    game["current_question"] = message.text.strip()
    game["votes"] = {}
    turn_seq = game["turn_seq"]

    poll_msg = await message.reply(
        f"❓ {mention(uid, game['players'][uid]['name'])}: <i>{esc(game['current_question'])}</i>\n\n"
        f"Ovoz bering (⏳ {VOTE_TIMEOUT}s):",
        reply_markup=yes_no_kb(0, 0),
        parse_mode="HTML"
    )
    game["poll_msg_id"] = poll_msg.message_id
    game["deadline"] = time.time() + VOTE_TIMEOUT
    game["timer_task"] = asyncio.create_task(
        vote_timer(chat_id, message.chat.title or game.get("chat_title") or "Guruh", turn_seq)
    )


@dp.callback_query(F.data.startswith(("vote:", "gvote:")))
async def on_any_vote(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    game = games.get(chat_id)
    if not game or game["status"] != "playing":
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "vote_inactive"))
        return

    phase = game["phase"]
    if phase == "voting_question" and callback.data.startswith("vote:"):
        choice = callback.data.split(":")[1]
    elif phase == "voting_guess" and callback.data.startswith("gvote:"):
        choice = callback.data.split(":")[1]
    else:
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "vote_closed"))
        return

    voter_id = callback.from_user.id
    if voter_id not in game["players"] or voter_id == current_player_id(game):
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "vote_denied"), show_alert=True)
        return

    upsert_profile(voter_id, callback.from_user.full_name, callback.from_user.username)
    game["votes"][voter_id] = choice
    await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "vote_ok"))

    if phase == "voting_question":
        c1 = sum(1 for v in game["votes"].values() if v == "yes")
        c2 = sum(1 for v in game["votes"].values() if v == "no")
        kb = yes_no_kb(c1, c2)
    else:
        c1 = sum(1 for v in game["votes"].values() if v == "win")
        c2 = sum(1 for v in game["votes"].values() if v == "lose")
        kb = guessed_vote_kb(c1, c2)

    expected = len(game["players"]) - 1
    if len(game["votes"]) >= expected:
        await resolve_votes(chat_id, callback.message.chat.title or game.get("chat_title") or "Guruh")
    else:
        try:
            await callback.message.edit_reply_markup(reply_markup=kb)
        except Exception:
            pass


@dp.callback_query(F.data == "finish_vote")
async def on_finish_vote(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    game = games.get(chat_id)
    if not game or not game["phase"].startswith("voting_"):
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "vote_missing"))
        return

    if not game["votes"]:
        await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "vote_empty"), show_alert=True)
        return

    await callback.answer(bot_locale.game_alert(stats_data, callback.from_user.id, "vote_done"))
    await resolve_votes(chat_id, callback.message.chat.title or game.get("chat_title") or "Guruh")


@web.middleware
async def cors_middleware(request: web.Request, handler):
    if request.method == "OPTIONS":
        resp = web.Response(status=200)
    else:
        resp = await handler(request)
    if request.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type, X-Telegram-Init-Data"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp



LEVELS = [(0,"Boshlovchi"),(10,"Havaskor"),(25,"Izquvar"),(50,"Bilimdon"),(100,"Professional"),(250,"Usta"),(500,"Afsona"),(1000,"Mutlaq daho")]
LEAGUES = [(0,"Bronza"),(100,"Kumush"),(300,"Oltin"),(600,"Platina"),(1000,"Olmos"),(2000,"Master"),(3500,"Legend")]

def progress_profile(uid):
    key = str(uid)
    wins = stats_data["wins"].get(key, 0)
    trophies = stats_data["trophies"].get(key, 0)
    return {"level": next(n for v,n in reversed(LEVELS) if wins >= v), "league": next(n for v,n in reversed(LEAGUES) if trophies >= v), "milestones": [{"wins":v,"name":n,"unlocked":wins>=v} for v,n in LEVELS], "months":stats_data.get("progress_events",{}).get(key,{}), "wins":wins, "trophies":trophies}

async def api_progress(request):
    user = await authenticate_request(request)
    if not user: return web.json_response({"ok":False}, status=401)
    return web.json_response({"ok":True, **progress_profile(user["id"])})

async def api_owner_overview(request):
    user = await authenticate_request(request)
    if not user or user["id"] != OWNER_ID: return web.json_response({"ok":False}, status=403)
    return web.json_response({"ok":True,"users":len(stats_data["users"]),"groups":len(stats_data["groups"]),"mini_rooms":sum(r.get("status") in ("lobby","playing") for r in rooms.values()),"economy":stats_data.get("diamond_totals",{}),"feedback":stats_data.get("feedback",[])})

async def api_feedback(request):
    user = await authenticate_request(request)
    if not user: return web.json_response({"ok":False}, status=401)
    body = await request.json()
    msg = str(body.get("text", "")).strip()[:1000]
    if not msg: return web.json_response({"ok":False}, status=400)
    entries = stats_data.setdefault("feedback", [])
    if any(e["uid"] == user["id"] and time.time()-e["ts"] < 60 for e in entries[-100:]): return web.json_response({"ok":False,"error":"Bir daqiqa kuting"},status=429)
    entries.append({"uid":user["id"],"text":msg,"ts":time.time()})
    save_stats(stats_data)
    return web.json_response({"ok":True})


COSMETICS = {"galaxy": ("Galaxy ramka", 100), "royal": ("Royal ramka", 150), "ice": ("Ice ramka", 100), "fire": ("Fire ramka", 120), "emerald": ("Emerald ramka", 120), "midnight": ("Midnight banner", 150)}

COSMETICS.update({"legend": ("Legend ramka", 250), "lightning": ("Lightning ramka", 180), **{ "banner_"+k: (k.title()+" banner", 150) for k in ("galaxy","royal","ice","fire","emerald")}})

async def api_extras(request):
    user = await authenticate_request(request)
    if not user:
        return web.json_response({"ok": False}, status=401)
    uid = str(user["id"])
    extra = stats_data.setdefault("extras", {}).setdefault(uid, {})
    if request.method == "POST":
        body = await request.json()
        action = body.get("action")
        key = str(body.get("key", ""))
        if action == "buy" and key in COSMETICS:
            if upgrade.root(stats_data).get("freeze"):
                return web.json_response({"ok":False,"error":"Do‘kon vaqtincha yopilgan"},status=503)
            owned = extra.setdefault("owned", [])
            price = COSMETICS[key][1]
            if key not in owned:
                if stats_data["diamonds"].get(uid, 0) < price:
                    return web.json_response({"ok": False, "error": "Olmos yetarli emas"}, status=400)
                economy.commit(stats_data, uid, -price, "cosmetic", lambda: owned.append(key), save_stats)
        elif action == "equip" and (key == "" or key in extra.get("owned", [])):
            if not equip(extra, key, body.get("slot")):
                return web.json_response({"ok": False}, status=400)
        elif action == "showcase":
            extra["showcase"] = [k for k in body.get("items", []) if k in extra.get("owned", [])][:6]
        else:
            return web.json_response({"ok": False}, status=400)
        save_stats(stats_data)
    wins = stats_data["wins"].get(uid, 0)
    games_count = stats_data["games_played"].get(uid, 0)
    achievements = [{"name": n, "unlocked": wins >= v, "target": v} for v,n in LEVELS if v] + [{"name": "Birinchi g‘alaba", "unlocked": wins >= 1, "target": 1}]
    return web.json_response({"ok": True, "passport": "MK-" + uid, "wins": wins, "games": games_count, "achievements": achievements, "catalog": [{"key": k, "name": v[0], "price": v[1]} for k,v in COSMETICS.items()], "owned": extra.get("owned", []), "equipped": extra.get("equipped", ""), "cosmetics": visible_cosmetics(extra), "showcase": extra.get("showcase", []), "history": extra.get("history", []), "months": stats_data.get("progress_events", {}).get(uid, {})})

async def api_premium(request):
    user = await authenticate_request(request)
    if not user: return web.json_response({"ok":False},status=401)
    uid=user["id"]
    r=upgrade.root(stats_data)
    p=upgrade.player(stats_data,uid)
    try:
        if request.method == "POST":
            b=await request.json(); a=b.get("action")
            if a=="claim":
                if r.get("freeze") or r.get("reward_freeze"): raise ValueError("Olmos amallari vaqtincha yopilgan")
                upgrade.claim(stats_data,uid,b.get("key"))
            elif a=="vote" and r.get("flags",{}).get("polls",True): upgrade.vote(stats_data,uid,b.get("key"),b.get("choice"))
            elif a=="referral":
                if not upgrade.referral_register(stats_data,uid,b.get("inviter")): raise ValueError("Taklif qabul qilinmadi")
            elif a=="privacy": p["private"]=bool(b.get("private"))
            elif a=="owner" and uid==OWNER_ID:
                k=b.get("key")
                if k=="maintenance": r[k]=bool(b.get("value"))
                elif k=="event": upgrade.create_event(stats_data,b.get("title"),int(b.get("start")),int(b.get("end")),b.get("description",""),b.get("souvenir",False),b.get("diamonds",0), b.get("theme",""), b.get("music",""))
                elif k=="poll": upgrade.create_poll(stats_data,b.get("title"),b.get("options"),int(b.get("hours",24)))
                elif k=="flag" and b.get("flag") in ("polls","daily_tasks"): r.setdefault("flags",{})[b["flag"]]=bool(b.get("value"))
                else: raise ValueError("Noma’lum amal")
            else: raise ValueError("Ruxsat yo‘q yoki amal noma’lum")
            save_stats(stats_data)
    except (ValueError,TypeError,KeyError) as e:
        return web.json_response({"ok":False,"error":str(e)},status=400)
    result={"ok":True,"tasks":upgrade.daily(stats_data,uid) if r.get("flags",{}).get("daily_tasks",True) else [],"polls":upgrade.public_polls(stats_data,uid) if r.get("flags",{}).get("polls",True) else [],"streak":p.get("best_streak",0),"maintenance":r.get("maintenance",False)}
    result.update(referrals=p.get("referral_count",0),souvenirs=p.get("souvenirs",[]),events=upgrade.events(stats_data))
    me=await bot.get_me()
    result["referral_link"]=f"https://t.me/{me.username}?startapp=ref_{uid}"
    if uid==OWNER_ID: result["owner"]={"flags":r.get("flags",{}),"maintenance":r.get("maintenance",False)}
    return web.json_response(result,headers={"Cache-Control":"no-store"})

async def api_center(request):
    user = await authenticate_request(request)
    if not user: return web.json_response({"ok":False},status=401)
    uid = user["id"]
    try:
        if request.method == "POST":
            body = await request.json()
            if body.get("action") in ("reply", "announce"):
                center.owner_action(stats_data,uid,OWNER_ID,body)
            else: center.settings(stats_data,uid,body)
            save_stats(stats_data)
        result = center.view(stats_data,uid)
        if uid == OWNER_ID:
            result["owner"] = {"feedback": [dict(index=i, **e) for i,e in enumerate(stats_data.get("feedback",[]))][-100:], "users":len(stats_data["users"]), "groups":len(stats_data["groups"]), "economy":stats_data.get("diamond_totals",{})}
        return web.json_response({"ok":True,**result},headers={"Cache-Control":"no-store"})
    except PermissionError: return web.json_response({"ok":False},status=403)
    except (ValueError,TypeError,KeyError,AttributeError) as e: return web.json_response({"ok":False,"error":str(e)},status=400)

async def api_public_profile(request):
    user = await authenticate_request(request)
    if not user: return web.json_response({"ok":False},status=401)
    profile = center.public_profile(stats_data,user["id"],request.query.get("id",""))
    return web.json_response({"ok":bool(profile),"profile":profile},status=200 if profile else 404,headers={"Cache-Control":"no-store"})

async def api_control(request):
    user = await authenticate_request(request)
    if not user or user["id"] != OWNER_ID:
        return web.json_response({"ok":False}, status=403)
    if request.method == "POST":
        try:
            body = await request.json()
            if body.get("action") in ("reward_freeze", "release_rewards"):
                rewards.control(stats_data, user["id"], OWNER_ID, body["action"], body.get("value"), save_stats)
            elif body.get("action") == "close_room":
                rid = body.get("room_id")
                if not isinstance(rid, str): raise ValueError("Xona ID xato")
                async with get_room_lock(rid):
                    room = rooms.get(rid)
                    if not room or room.get("status") not in ("lobby", "playing"):
                        raise ValueError("Faol xona topilmadi")
                    cancel_room_timer(room)
                    task = room.pop("lobby_timer_task", None)
                    if task and not task.done(): task.cancel()
                    room.update(status="finished", phase="finished", deadline=0)
                    add_room_chat(room, None, "Tizim", "Administrator xonani yopdi.", "system")
                    audit = upgrade.root(stats_data).setdefault("audit", [])
                    audit.append({"action":"close_room", "room_id":rid, "ts":time.time()})
                    del audit[:-200]
            else:
                owner_tools.apply(stats_data,user["id"],OWNER_ID,body)
            if body.get("action") not in ("reward_freeze", "release_rewards"):
                save_stats(stats_data)
        except (ValueError,TypeError,KeyError) as e:
            return web.json_response({"ok":False,"error":str(e)},status=400)
    r=upgrade.root(stats_data)
    return web.json_response({"ok":True,"users":len(stats_data["users"]),"groups":len(stats_data["groups"]),"rooms":sum(x.get("status") in ("lobby","playing") for x in rooms.values()),"economy":stats_data.get("diamond_totals",{}),"maintenance":r.get("maintenance",False),"freeze":r.get("freeze",False),"reward_freeze":r.get("reward_freeze",False),"pending_rewards":rewards.pending_summary(stats_data),"active_rooms":[{"id":rid,"status":x.get("status")} for rid,x in rooms.items() if x.get("status") in ("lobby","playing")],"feedback":[dict(e,index=i) for i,e in enumerate(stats_data.get("feedback",[]))][-100:],"audit":r.get("audit",[])[-30:],"events":upgrade.events(stats_data,True),"polls":owner_tools.poll_summary(stats_data),"flags":{k:r.get("flags",{}).get(k,True) for k in ("polls","daily_tasks")}},headers={"Cache-Control":"no-store"})

async def api_inbox(request):
    user=await authenticate_request(request)
    if not user: return web.json_response({"ok":False},status=401)
    if request.method=="POST":
        b=await request.json(); p=upgrade.player(stats_data,user["id"])
        for k in ("private","announcements"):
            if type(b.get(k)) is bool: p[k]=b[k]
        save_stats(stats_data)
    return web.json_response({"ok":True,**owner_tools.inbox(stats_data,user["id"])},headers={"Cache-Control":"no-store"})

async def api_roles(request):
    user = await authenticate_request(request)
    if not user or user['id'] != OWNER_ID:
        return web.json_response({'ok':False},status=403)
    try:
        mode = request.query.get('mode','random')
        if request.method == 'POST':
            body = await request.json()
            role_editor.apply(MODE_POOLS,stats_data,user['id'],OWNER_ID,body)
            save_stats(stats_data)
            mode = body['mode']
        return web.json_response({'ok':True,'modes':list(MODE_POOLS),'roles':role_editor.catalog(MODE_POOLS,stats_data,mode)},headers={'Cache-Control':'no-store'})
    except (ValueError,TypeError,KeyError):
        return web.json_response({'ok':False,'error':'Rol ma’lumotlari xato'},status=400)

async def api_spectate(request):
    import spectator
    user = await authenticate_request(request)
    if not user:
        return web.json_response({'ok':False},status=401)
    rid = request.query.get('room','').strip().upper()
    if rid not in rooms:
        return web.json_response({'ok':False,'error':'Xona topilmadi'},status=404)
    async with get_room_lock(rid):
        room = rooms.get(rid)
        if not room or room.get('status') not in ('playing','finished'):
            return web.json_response({'ok':False,'error':'Faol o‘yin topilmadi'},status=404)
        eligible, _, _ = await ensure_player_eligibility(user['id'], group_id=room.get('group_id'))
        if not eligible:
            return web.json_response({'ok':False,'error':'Kirish shartlari bajarilmagan'},status=403)
        return web.json_response({'ok':True,'room':spectator.live(room,max(0,int((room.get("deadline") or 0)-time.time())))},headers={'Cache-Control':'no-store'})

async def api_museum(request):
    import museum
    user = await authenticate_request(request)
    if not user:
        return web.json_response({'ok':False}, status=401)
    try:
        year = int(request.query.get('year', time.gmtime().tm_year))
        result = museum.report(stats_data, user['id'], year)
    except (ValueError, TypeError):
        return web.json_response({'ok':False}, status=400)
    return web.json_response({'ok':True, **result}, headers={'Cache-Control':'no-store'})

async def api_diagnostics(request):
    user = await authenticate_request(request)
    if not user or user["id"] != OWNER_ID:
        return web.json_response({"ok":False}, status=403)
    result = await asyncio.to_thread(diagnostics.snapshot, stats_data.copy(), rooms.copy(), games.copy(), STATS_FILE)
    return web.json_response({"ok":True, **result}, headers={"Cache-Control":"no-store"})

async def api_backups(request):
    user = await authenticate_request(request)
    if not user or user['id'] != OWNER_ID:
        return web.json_response({'ok':False}, status=403)
    try:
        if request.method == 'POST':
            await asyncio.to_thread(backups.create, STATS_FILE, 'private_backups')
        result = await asyncio.to_thread(backups.inventory, 'private_backups')
        return web.json_response({'ok':True,'backups':result}, headers={'Cache-Control':'no-store'})
    except (OSError, ValueError):
        return web.json_response({'ok':False,'error':'Backup failed'}, status=503)

async def api_economy(request):
    user = await authenticate_request(request)
    if not user or user["id"] != OWNER_ID:
        return web.json_response({"ok":False}, status=403)
    return web.json_response({"ok":True, **economy.report(stats_data), "transactions": economy.transactions(stats_data, request.query.get("flagged") == "1")}, headers={"Cache-Control":"no-store"})

from sandbox_game import Sandbox
owner_sandbox = Sandbox()

async def api_sandbox(request):
    user = await authenticate_request(request)
    if not user or user['id'] != OWNER_ID:
        return web.json_response({'ok':False}, status=403)
    try:
        if request.method == 'POST':
            data = await request.json()
            result = owner_sandbox.action(data.get('action'), data.get('text'))
        else:
            result = owner_sandbox.state()
        return web.json_response({'ok':True, **result}, headers={'Cache-Control':'no-store'})
    except (ValueError, AttributeError, TypeError):
        return web.json_response({'ok':False,'error':'Invalid sandbox action'}, status=400)

import language
import bot_locale

async def api_language(request):
    user = await authenticate_request(request)
    if not user:
        return web.json_response({'ok': False}, status=401)
    headers = {'Cache-Control': 'no-store'}
    if request.method == 'POST':
        try:
            body = await request.json()
            value = language.set_language(stats_data, user['id'], body.get('language'), save_stats)
        except (ValueError, TypeError, AttributeError):
            return web.json_response({'ok': False}, status=400, headers=headers)
    else:
        value = language.get(stats_data, user['id'])
    return web.json_response({'ok': True, 'language': value}, headers=headers)

async def start_web_server():
    app = web.Application(middlewares=[cors_middleware])
    drive_club.install(app)
    asset_root = os.path.dirname(os.path.abspath(__file__))
    audio_root = os.path.join(asset_root, "audio")
    if os.path.isdir(audio_root):
        app.router.add_static("/audio/", audio_root, show_index=False)
    app.router.add_get("/api/language", api_language)
    app.router.add_post("/api/language", api_language)
    app.router.add_get("/api/sandbox", api_sandbox)
    app.router.add_post("/api/sandbox", api_sandbox)
    app.router.add_get("/api/economy", api_economy)
    app.router.add_get("/api/backups", api_backups)
    app.router.add_post("/api/backups", api_backups)
    app.router.add_get("/api/diagnostics", api_diagnostics)
    app.router.add_get("/api/museum", api_museum)
    app.router.add_get("/api/spectate", api_spectate)
    app.router.add_get("/api/roles", api_roles)
    app.router.add_post("/api/roles", api_roles)
    app.router.add_get("/api/center", api_center)
    app.router.add_post("/api/center", api_center)
    app.router.add_get("/api/public-profile", api_public_profile)
    app.router.add_get("/api/control", api_control)
    app.router.add_post("/api/control", api_control)
    app.router.add_get("/api/inbox", api_inbox)
    app.router.add_post("/api/inbox", api_inbox)
    app.router.add_get("/api/premium", api_premium)
    app.router.add_post("/api/premium", api_premium)
    app.router.add_get("/api/state", api_state)
    app.router.add_get("/api/room/updates", api_room_updates)
    app.router.add_get("/api/extras", api_extras)
    app.router.add_post("/api/extras", api_extras)
    app.router.add_get("/api/progress", api_progress)
    app.router.add_get("/api/owner/overview", api_owner_overview)
    app.router.add_post("/api/feedback", api_feedback)
    app.router.add_post("/api/room/create", api_room_create)
    app.router.add_post("/api/room/join", api_room_join)
    app.router.add_post("/api/room/start", api_room_start)
    app.router.add_post("/api/room/chat", api_room_chat)
    app.router.add_post("/api/room/chat/react", api_room_chat_react)
    app.router.add_post("/api/room/action", api_room_action)
    app.router.add_get("/api/league",api_league)
    app.router.add_post("/api/league",api_league)
    app.router.add_post("/api/shop/buy", api_shop_buy)
    app.router.add_post("/api/bonus/claim", api_bonus_claim)

    index_path = os.path.join(asset_root, "index.html")
    if os.path.exists(index_path):
        async def serve_index(request: web.Request):
            return web.FileResponse(index_path, headers={"Cache-Control": "no-cache"})
        app.router.add_get("/", serve_index)
        app.router.add_get("/app", serve_index)
        app.router.add_get("/app/", serve_index)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, WEB_HOST, WEB_PORT)
    await site.start()


RECOVERY_FILE = "private_game_state.json"
CRASH_FILE = "private_game_checkpoint.json"

async def checkpoint_loop():
    while True:
        try:
            recovery.checkpoint(CRASH_FILE, STATS_FILE, rooms, games)
        except Exception:
            logging.exception("Game checkpoint failed")
        await asyncio.sleep(5)


async def restore_games():
    try:
        saved_rooms, saved_games = recovery.recover_latest(RECOVERY_FILE, CRASH_FILE, STATS_FILE)
        # Persist the recovered state before removing the graceful snapshot.
        recovery.checkpoint(CRASH_FILE, STATS_FILE, saved_rooms, saved_games)
        if os.path.exists(RECOVERY_FILE):
            os.unlink(RECOVERY_FILE)
    except (OSError, ValueError, KeyError, TypeError):
        logging.exception("Game recovery failed; preserving snapshots and stopping startup")
        raise
    # Repair repeated IDs from older versions after the 80-message window rolled over.
    for saved in saved_rooms.values():
        last_id = 0
        for message in saved.get("chat", []):
            last_id = max(last_id + 1, message.get("id", 0))
            message["id"] = last_id
        notify_room(saved)
    rooms.update(saved_rooms)
    games.update(saved_games)
    for rid, room in rooms.items():
        if room.get("status") == "lobby":
            room["lobby_timer_task"] = asyncio.create_task(room_lobby_timer(rid))
        elif room.get("status") == "playing":
            phase = room.get("phase", "")
            if phase == "waiting_question" or phase.startswith("voting_"):
                fn = room_turn_timer if phase == "waiting_question" else room_vote_timer
                room["timer_task"] = asyncio.create_task(fn(rid, room["turn_seq"]))
    for cid, game in games.items():
        if game.get("status") == "lobby":
            game["timer_task"] = asyncio.create_task(group_lobby_timer(cid, game))
        elif game.get("status") == "playing":
            phase = game.get("phase", "")
            if phase == "waiting_question" or phase.startswith("voting_"):
                fn = turn_timer if phase == "waiting_question" else vote_timer
                game["timer_task"] = asyncio.create_task(fn(cid, game.get("chat_title", "Guruh"), game["turn_seq"]))

async def main():
    try:
        await bot.set_my_description(SHORT_BOT_DESCRIPTION)
    except Exception:
        pass
    await restore_games()
    await start_web_server()
    checkpoint_task = asyncio.create_task(checkpoint_loop())
    backup_task = asyncio.create_task(backups.monitor(STATS_FILE, "private_backups"))
    monitor_task = asyncio.create_task(diagnostics.monitor(bot, OWNER_ID, stats_data, rooms, games, STATS_FILE, save_stats))
    try:
        await dp.start_polling(bot)
    finally:
        checkpoint_task.cancel()
        await asyncio.gather(checkpoint_task, return_exceptions=True)
        recovery.checkpoint(RECOVERY_FILE, STATS_FILE, rooms, games)
        if os.path.exists(CRASH_FILE):
            os.unlink(CRASH_FILE)
        backup_task.cancel()
        monitor_task.cancel()
        await asyncio.gather(monitor_task, backup_task, return_exceptions=True)


if __name__ == "__main__":
    asyncio.run(main())