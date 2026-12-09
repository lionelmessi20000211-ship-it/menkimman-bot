import asyncio
import html
import json
import os
import random
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

# 1. @BotFather dan olingan tokenni shu yerga qo'ying
BOT_TOKEN = "9172408177:AAFo5P6r0BySbH71ziWUh4-tL1GSL4o_xYw"
CHANNEL_URL = "https://t.me/+BVCBcxFCg8MxZGEy"
GROUP_URL = "https://t.me/menkimmanofficial"

# Faqat sizga ko'rinadigan statistika uchun o'z Telegram ID ingizni yozing
OWNER_ID = 7035865163

STATS_FILE = "stats.json"

# 2. O'yin vaqt chegaralari (soniyalarda)
TURN_TIMEOUT = 40   # Savol yozish yoki "Javobni topdim" bosish vaqti
VOTE_TIMEOUT = 20   # Guruhda ovoz berish vaqti
MAX_MISSED_TURNS = 3

# 3. Hamma biladigan saralangan mashhur obraz, shaxs, narsa va sportchilar
# Format: (Nomi, Qisqacha ta'rif, Toifa: "general" | "sport")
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
    ("Usta Shifu", "Poni kung-fuga o‘rgatgan ustoz.", "general"),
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

SHORT_BOT_DESCRIPTION = (
    "«Men kimman?» guruh o‘yin boti: rollar taqsimlanadi, savol-javob va ovoz berish orqali kimligingizni toping."
)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

games: dict[int, dict] = {}
pending_guess: dict[int, int] = {}


def load_stats() -> dict:
    base = {
        "users": [],
        "groups": [],
        "scores": {},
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
                    "groups": list(data.get("groups", [])),
                    "scores": dict(data.get("scores", {})),
                    "profiles": dict(data.get("profiles", {})),
                    "group_scores": dict(data.get("group_scores", {})),
                    "legacy_migrated": bool(data.get("legacy_migrated", False)),
                }
        except Exception:
            pass
    return base


def save_stats(data: dict):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


stats_data = load_stats()


def migrate_legacy_scores_to_group(chat_id: int):
    if stats_data.get("legacy_migrated"):
        return
    if stats_data.get("scores") and not stats_data.get("group_scores"):
        cid_str = str(chat_id)
        stats_data["group_scores"][cid_str] = dict(stats_data["scores"])
        stats_data["legacy_migrated"] = True
        save_stats(stats_data)


def esc(text: str) -> str:
    return html.escape(str(text))


def mention(uid: int, name: str) -> str:
    return f'<a href="tg://user?id={uid}">{esc(name)}</a>'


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


def record_user(user_id: int | None, full_name: str | None = None, username: str | None = None):
    if not user_id:
        return
    uid_str = str(user_id)
    changed = False
    if uid_str not in stats_data["users"]:
        stats_data["users"].append(uid_str)
        changed = True
    if changed:
        save_stats(stats_data)
    upsert_profile(user_id, full_name, username)


def record_group(chat_id: int):
    cid_str = str(chat_id)
    if cid_str not in stats_data["groups"]:
        stats_data["groups"].append(cid_str)
        save_stats(stats_data)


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
    "🎭 <b>«Men kimman?» guruh o‘yin botiga xush kelibsiz!</b>\n\n"
    "📌 <b>O‘yin qanday o‘ynaladi?</b>\n"
    "1. O‘yin boshlanganda har bir ishtirokchiga shaxsiy xabarda <b>o‘zidan boshqa barchaning roli (mashhur qahramon, shaxs yoki biror narsa) va qisqacha ta’rifi</b> yuboriladi. O‘z rolingizni faqat boshqalar biladi!\n"
    f"2. Navbati kelgan o‘yinchi botning navbat xabariga <b>reply</b> qilib <b>«Ha» yoki «Yo‘q»</b> deb javob beriladigan savol yozadi (<b>{TURN_TIMEOUT} soniya</b> vaqt beriladi).\n"
    f"3. Guruhdagilar <b>✅ Ha</b> yoki <b>❌ Yo‘q</b> tugmasini bosadi (<b>{VOTE_TIMEOUT} soniya</b>). Qaysi javob ko‘p bo‘lsa, o‘sha javob to‘g‘ri hisoblanadi.\n"
    "4. Kimligingizni (yoki qanday narsa ekaningizni) topganingizda, navbatingiz kelganda <b>«💡 Javobni topdim»</b> tugmasini bosing va shu yerga javobni yozing. Guruh <b>🏆 Topdi / ❌ Topmadi</b> deb ovoz beradi!\n"
    f"5. Ketma-ket <b>{MAX_MISSED_TURNS} marta</b> savol bermagan o‘yinchi <b>o‘yindan chiqariladi</b> va yutqazgan hisoblanadi.\n"
    "6. <b>Oxirgi 1 kishi</b> topolmay qolganda o‘yin tugaydi va o‘sha o‘yinchi <b>yutqazgan</b> deb e’lon qilinadi.\n\n"
    "⚙️ <b>Guruhda o‘ynash tartibi:</b>\n"
    "• Avval shu yerda menga bir marta /start bosgan bo‘ling.\n"
    "• Meni guruhga qo‘shing va guruhda /newgame yuboring.\n"
    "• O‘g‘il bola yoki Qiz bola tugmasi orqali qo‘shiling (qiz bolalarga sportchilar tushmaydi).\n"
    "• /startgame bosib o‘yinni boshlang, to‘xtatish uchun /endgame, davom ettirish uchun /continue yuboring.\n"
    "• Statistika: /groupstat (guruh reytingi) va /perstat (shaxsiy balingiz)."
)

START_TEXT = (
    "🆕 <b>Yangilik:</b> Yaqinda botga <b>Bunker</b> o‘yini ham qo‘shiladi!\n"
    "📢 Yangiliklar va o‘yindagi xatoliklar bo‘yicha murojaat uchun kanalimizga qo‘shiling.\n"
    "👥 Umumiy hamma bilan o‘ynash uchun rasmiy guruhimiz: @menkimmanofficial\n\n"
    + GUIDE_TEXT
)


def start_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Umumiy o‘yin guruhi", url=GROUP_URL)],
        [InlineKeyboardButton(text="📢 Kanal (yangiliklar & xatoliklar)", url=CHANNEL_URL)],
    ])


def continue_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="▶️ Continue", callback_data="admin_continue")]
    ])


async def is_group_admin(chat_id: int, user_id: int | None) -> bool:
    if not user_id:
        return False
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
        if p.get("guessed"):
            status = f"🏆 YUTDI (+{p.get('points', 0)} ball)"
        elif p.get("eliminated"):
            status = "🚫 CHIQARILDI (YUTQAZDI)"
        else:
            status = "💀 YUTQAZDI"
        lines.append(
            f"• <b>{esc(p['name'])}</b> — <b>{esc(p['role'])}</b> ({status})\n"
            f"  <i>{esc(p['desc'])}</i>"
        )
    return "\n".join(lines)


async def advance_turn(chat_id: int, chat_title: str):
    game = games.get(chat_id)
    if not game or game["status"] != "playing":
        return

    game["turn_idx"] = (game["turn_idx"] + 1) % len(game["order"])
    safe_title = chat_title or game.get("chat_title") or "Guruh"
    await next_turn(chat_id, safe_title)


async def turn_timer(chat_id: int, chat_title: str, turn_seq: int):
    try:
        await asyncio.sleep(TURN_TIMEOUT)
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
            await bot.send_message(
                chat_id,
                f"🚫 {mention(uid, name)} ketma-ket <b>{MAX_MISSED_TURNS} marta</b> savol bermagani uchun "
                f"<b>o‘yindan chiqarildi va yutqazdi</b>!\n"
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
        await asyncio.sleep(VOTE_TIMEOUT)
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

    try:
        await bot.send_message(
            uid,
            f"🎯 <b>{esc(safe_title)}</b> — <b>SIZNING NAVBATINGIZ!</b>\n"
            f"• Savol berish uchun guruhdagi navbat xabariga <b>reply</b> qilib savol yozing ({TURN_TIMEOUT}s).\n"
            f"• Yoki guruhdagi <b>«Javobni topdim»</b> tugmasini bosing!",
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
            game["guessed_count"] += 1
            asker["points"] = asker.get("points", 0) + pts
            add_points(
                asker_id,
                pts,
                chat_id=chat_id,
                full_name=asker.get("name"),
                username=asker.get("username"),
            )
            await bot.send_message(
                chat_id,
                f"🏆 <b>TABRIKLAYMIZ, {esc(asker['name'])} YUTDI (+{pts} ball)!</b>{note}\n"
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


@dp.message(Command("start"))
async def cmd_start(message: Message):
    u = message.from_user
    record_user(u.id if u else None, u.full_name if u else None, u.username if u else None)
    await message.answer(START_TEXT, reply_markup=start_kb(), parse_mode="HTML")


@dp.message(Command("help"))
async def cmd_help(message: Message):
    u = message.from_user
    record_user(u.id if u else None, u.full_name if u else None, u.username if u else None)
    await message.answer(GUIDE_TEXT, parse_mode="HTML")


@dp.message(Command("stats"))
async def cmd_stats(message: Message):
    if not message.from_user or message.from_user.id != OWNER_ID:
        return
    active_games = len(games)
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
        f"🎮 Faol o‘yinlar: <b>{active_games}</b>\n\n"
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
        await message.answer("Bu buyruq guruhlarda ishlaydi.\n\n" + GUIDE_TEXT, parse_mode="HTML")
        return

    if not await is_group_admin(message.chat.id, message.from_user.id if message.from_user else None):
        return

    record_group(message.chat.id)
    u = message.from_user
    record_user(u.id if u else None, u.full_name if u else None, u.username if u else None)

    me = await bot.get_me()
    old = games.pop(message.chat.id, None)
    if old:
        cancel_timer(old)

    games[message.chat.id] = {
        "status": "lobby",
        "chat_title": message.chat.title or "Guruh",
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
        "timer_task": None
    }

    await message.answer(
        f"🎭 <b>«Men kimman?» (@{esc(me.username)}) — yangi o‘yin ochildi!</b>\n"
        "1. Avval botga shaxsiy chatda /start bosing.\n"
        "2. Pastdagi tugmalardan o‘zingizga mosini bosib qo‘shiling.\n"
        "3. Kamida 2 kishi bo‘lgach /startgame yuboring.",
        reply_markup=join_kb(),
        parse_mode="HTML"
    )


@dp.callback_query(F.data.startswith("join_game:"))
async def on_join(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    user = callback.from_user
    record_user(user.id, user.full_name, user.username)
    gender = callback.data.split(":")[1]
    game = games.get(chat_id)

    if not game or game["status"] != "lobby":
        await callback.answer("Faol lobbi yo‘q.", show_alert=True)
        return

    if user.id in game["players"]:
        await callback.answer("Siz allaqachon o‘yindasiz!")
        return

    try:
        await bot.send_message(
            user.id,
            f"✅ <b>{esc(callback.message.chat.title or 'Guruh')}</b> guruhidagi o‘yinga qo‘shildingiz!",
            parse_mode="HTML"
        )
    except Exception:
        await callback.answer("Avval botga shaxsiy chatda /start bosing!", show_alert=True)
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
    }
    names = "\n".join(
        f"• {esc(p['name'])} ({'👨' if p['gender'] == 'male' else '👩'})"
        for p in game["players"].values()
    )
    await callback.message.edit_text(
        f"🎭 <b>«Men kimman?» lobbisi</b>\n\nIshtirokchilar ({len(game['players'])}):\n{names}\n\n"
        f"Boshlash uchun /startgame bosing.",
        reply_markup=join_kb(),
        parse_mode="HTML"
    )
    await callback.answer("Qo‘shildingiz!")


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

    if len(game["players"]) < 2:
        await message.answer("Kamida 2 o‘yinchi kerak.")
        return

    record_group(chat_id)
    migrate_legacy_scores_to_group(chat_id)
    safe_title = message.chat.title or game.get("chat_title") or "Guruh"
    game["chat_title"] = safe_title

    pids = list(game["players"].keys())
    random.shuffle(pids)

    used_roles = set()
    sorted_pids = sorted(pids, key=lambda u: 0 if game["players"][u]["gender"] == "female" else 1)

    for uid in sorted_pids:
        gender = game["players"][uid]["gender"]
        if gender == "female":
            pool = [r for r in ROLES if r[2] != "sport" and r[0] not in used_roles]
        else:
            pool = [r for r in ROLES if r[0] not in used_roles]

        role, desc, _ = random.choice(pool)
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
                f"🤫 <b>{esc(safe_title)}</b> — Rollar tarqatildi!\n"
                f"Boshqa o‘yinchilarning rollari va qisqacha ma’lumot:\n\n{others_text}",
                parse_mode="HTML"
            )
        except Exception:
            pass

    order_text = "\n".join(
        f"{idx + 1}. {esc(game['players'][uid]['name'])}"
        for idx, uid in enumerate(pids)
    )
    await message.answer(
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
        await callback.answer("Hozir bu tugma faol emas.", show_alert=True)
        return

    uid = callback.from_user.id
    if uid != current_player_id(game):
        await callback.answer("Hozir sizning navbatingiz emas!", show_alert=True)
        return

    upsert_profile(uid, callback.from_user.full_name, callback.from_user.username)
    game["players"][uid]["missed_turns"] = 0
    pending_guess[uid] = chat_id
    await callback.answer("Botga shaxsiy xabarda javobingizni yozing!")
    try:
        await bot.send_message(
            uid,
            "💡 <b>Javobni topdim</b> tugmasini bosdingiz!\n"
            "Siz <b>kim yoki nima deb o‘ylaysiz</b>? Javobni shu yerga yozib yuboring:",
            parse_mode="HTML"
        )
    except Exception:
        await callback.message.answer(
            f"⚠️ {mention(uid, game['players'][uid]['name'])}, avval botga shaxsiy chatda /start bosing!",
            parse_mode="HTML"
        )


@dp.message(F.chat.type == "private", F.text)
async def on_private_guess(message: Message):
    if message.text.startswith("/"):
        return

    uid = message.from_user.id
    upsert_profile(uid, message.from_user.full_name, message.from_user.username)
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
    await message.answer("✅ Taxminingiz guruhga yuborildi! Ovoz berish natijasini kuting.")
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
    game["timer_task"] = asyncio.create_task(
        vote_timer(chat_id, message.chat.title or game.get("chat_title") or "Guruh", turn_seq)
    )


@dp.callback_query(F.data.startswith(("vote:", "gvote:")))
async def on_any_vote(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    game = games.get(chat_id)
    if not game or game["status"] != "playing":
        await callback.answer("Ovoz berish faol emas.")
        return

    phase = game["phase"]
    if phase == "voting_question" and callback.data.startswith("vote:"):
        choice = callback.data.split(":")[1]
    elif phase == "voting_guess" and callback.data.startswith("gvote:"):
        choice = callback.data.split(":")[1]
    else:
        await callback.answer("Bu ovoz berish allaqachon yakunlangan.")
        return

    voter_id = callback.from_user.id
    if voter_id not in game["players"] or voter_id == current_player_id(game):
        await callback.answer("Siz bu savol/taxminga ovoz bera olmaysiz!", show_alert=True)
        return

    upsert_profile(voter_id, callback.from_user.full_name, callback.from_user.username)
    game["votes"][voter_id] = choice
    await callback.answer("Ovozingiz qabul qilindi!")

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
        await callback.answer("Faol ovoz berish yo‘q.")
        return

    if not game["votes"]:
        await callback.answer("Hali hech kim ovoz bermadi!", show_alert=True)
        return

    await callback.answer("Yakunlandi!")
    await resolve_votes(chat_id, callback.message.chat.title or game.get("chat_title") or "Guruh")


async def main():
    try:
        await bot.set_my_description(SHORT_BOT_DESCRIPTION)
    except Exception:
        pass
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
