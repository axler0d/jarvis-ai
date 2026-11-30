# Bekmirza Jarvis — Windows uchun boshlang‘ich versiya

Terminalda ishlaydigan ovozli AI yordamchi. GitHub kodni saqlaydi; dastur mikrofon va
hujjatlaringizga kirish uchun **sizning Windows kompyuteringizda** ishlashi kerak.
Railway sizning mahalliy mikrofon va fayllaringizga kira olmaydi.

## Nimalar ishlaydi?

- Enter bosilganda 8 soniya nutq yoziladi; mahalliy ovoz namunasi bilan solishtiriladi.
- Mos kelgan ovoz matnga aylantiriladi; o‘zbekcha javob sun’iy ovoz bilan o‘qiladi.
- Faqat siz tanlagan papkalardagi TXT/MD/JSON/CSV matnlarini o‘qish.
- CSV/XLSX sonli ustunida jami, min, max va o‘rtachani hisoblash; aniq arifmetika.
- Yangi TXT/MD/CSV/JSON hisobot yaratish. Mavjud fayl almashtirilmaydi.
- Fayl ma’lumoti/natijasini AI’ga yuborish va yozishdan avval ekranda tasdiq.

Bu versiya mavjud Excel kataklarini tahrirlamaydi, Excel formulalarini qayta
hisoblamaydi, makros yoki Windows buyruqlarini bajarmaydi. Doimiy tinglash yo‘q.
Har bir savol mustaqil: to‘liq yo‘l va topshiriqni bitta savolda ayting.

## 1. O‘rnatish

Windows 11, **Python 3.11 x64**, mikrofon va internet kerak. Mavjud Python’ingiz
bilan yonma-yon Python 3.11 o‘rnatishingiz mumkin; alohida .venv ishlatiladi.

1. Arxivni oching (GitHub: Code → Download ZIP).
2. `setup_windows.bat` ni ishga tushiring. PyTorch kutubxonasi katta hajmda yuklanadi.
3. `.env` faylini Notepad’da oching; `OPENAI_API_KEY` ga API kalitingizni kiriting.
   Kalitni chatga yoki GitHub’ga yubormang.
4. `OPENAI_MODEL` hisobingizda ishlaydigan tool-calling model bo‘lsin. Namunada
   `gpt-4.1-mini` ko‘rsatilgan. STT/TTS modellari ham .env orqali o‘zgartiriladi.

API uchun internet va hisobingizda yetarli limit/balans kerak. Bu offline dastur emas.
Hozirgi ulanish OpenAI API uchun; boshqa provayderlar hali qo‘shilmagan.

## 2. Ruxsat beriladigan papka

Masalan, `C:\Users\SIZ\Documents\JarvisHisob` papkasini Windows’da yarating.
Loyiha kodini shu papkaga joylamang. PowerShell’ni loyiha papkasida ochib bajaring:

```powershell
.\.venv\Scripts\python.exe -m jarvis grant
```

Papkaning to‘liq yo‘lini kiriting. Yangi hisobot yozishga ruxsat uchun `HA` yozing.
Yakuniy ruxsatni ham `HA` bilan tasdiqlang. Har bir papka uchun alohida takrorlang.
Hech bir papkaga avtomatik ruxsat berilmaydi.

Bekor qilish: dasturni yoping, `permissions.json` dagi tegishli `grants` elementini
olib tashlang va qayta ishga tushiring. AI ruxsatlarni o‘zi o‘zgartira olmaydi.

## 3. Ovozingizni tanitish

```powershell
.\.venv\Scripts\python.exe -m jarvis enroll
```

Jim xonada uchta turli gapni 8 soniyadan ayting. Masalan:

- «Mening ismim Bekmirza. Bugungi ishlarimni rejalashtirishga yordam ber.»
- «Daromad va xarajatlarni hisoblab, jami natijani aytib ber.»
- «Faqat men tanlagan papkalardagi hujjatlar bilan ishlashingni xohlayman.»

Ovoz namunasi `state/voice.npy` da saqlanadi va GitHub/API’ga yuborilmaydi.
Qayta ro‘yxatdan o‘tish uchun Jarvis’ni yoping va ushbu faylni qo‘lda o‘chiring.

## 4. Ishlatish

`start_windows.bat` ni oching yoki:

```powershell
.\.venv\Scripts\python.exe -m jarvis voice
```

Enter bosing, 8 soniya ichida gapiring. Transkripsiya to‘g‘ri bo‘lsa `HA` yozing.
Faylni o‘qish/natijani yuborish/yozish so‘ralganda ko‘rsatilgan mazmunni tekshiring.
Tasdiq uchun `HA`, bekor qilish uchun istalgan boshqa javob. Chiqish: `/exit` yoki Ctrl+C.

Misollar (`SIZ` o‘rniga Windows foydalanuvchingiz nomini yozing):

- «2500000 ning 12 foizini hisobla.»
- «C:\Users\SIZ\Documents\JarvisHisob papkasidagi fayllarni ko‘rsat.»
- «C:\Users\SIZ\Documents\JarvisHisob\savdo.csv faylidagi Summa ustunini hisobla.»
- «C:\Users\SIZ\Documents\JarvisHisob\savdo.xlsx faylidagi Summa ustunini hisoblab,
  natijani C:\Users\SIZ\Documents\JarvisHisob\hisobot.txt fayliga saqla.»

CSV: UTF-8, vergul bilan ajratilgan; 1-qator sarlavha. Sonlar `1500.50` ko‘rinishida,
minglik ajratkichsiz. XLSX’dagi sonli ustunda formula bo‘lsa dastur uni rad etadi;
eskirgan formula natijasini to‘g‘ri hisob sifatida ishlatmaydi.
Chegaralar: fayl 5 MB, jadval 20000 qator, XLSX 200 ustun, matn 16000 belgi.

## Tekshirish

```powershell
.\.venv\Scripts\python.exe -m jarvis check
.\.venv\Scripts\python.exe -m jarvis text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`text` — matnli diagnostika; ovoz tekshirilmaydi, fayl ruxsatlari saqlanadi.
`check` API ishlashini emas, ruxsatlar va ovoz namunasining mavjudligini ko‘rsatadi.
Windows: Параметры → Конфиденциальность и безопасность → Микрофон bo‘limida
ish stoli dasturlariga mikrofon ruxsatini yoqing.

## Ovoz va xavfsizlik chegaralari

Ovoz o‘xshashligi shaxsni mutlaq tasdiqlamaydi: yozib olingan yoki sun’iy ovoz
aldashi mumkin. `speaker_threshold: 0.80` boshlang‘ich, kalibrlanmagan qiymat.
O‘z ovozingiz va boshqa kishining ovozi bilan kamida 10 tadan sinang. Noto‘g‘ri
qabul bo‘lsa foydalanishni to‘xtatib chegarani oshiring. Shovqin, qisqa nutq va
mikrofon farqi rad etishlarga olib kelishi mumkin. O‘zbekcha transkripsiya/talaffuz
sifati sizning qurilmangizda tekshirilishi kerak.

Ruxsatlar dastur darajasida; bu Windows sandbox emas. Lokal foydalanuvchi kod yoki
sozlamalarni o‘zgartira oladi. Alohida Windows hisobidan foydalaning. Ruxsatli papkaga
API kalitlari kabi maxfiy fayllarni joylamang. Ish paytida junction/symlink yo‘llarini
o‘zgartirmang. Tekshiruvlar zararli parallel lokal dasturlarga qarshi to‘liq izolyatsiya emas.

Mos kelmagan ovoz API’ga yuborilmaydi. Mos kelgan buyruq audiosi transkripsiya uchun,
savol va tasdiqlangan fayl/natija matnlari javob uchun OpenAI’ga yuboriladi. Javob
ovozga aylantirish uchun ham yuboriladi. Xom audio va suhbat tarixi diskka yozilmaydi.

## Sinov holati

Ruxsatlar, symlink orqali chiqish, yozishni rad etish, ustidan yozmaslik, CSV formula
himoyasi, son tekshiruvi va CSV/XLSX hisoblari uchun 10 ta avtomatik test o‘tdi.
Haqiqiy Windows mikrofoni, ovoz modeli va API kaliti bilan to‘liq sinov hali bajarilmadi;
uni sizning kompyuteringizda yakunlash kerak. Windows o‘rnatish ham shu yerda tekshirilmagan.

## GitHub uchun

Yuboriladi: kod, tests, README, requirements, .env.example, .gitignore va .bat fayllari.
Yuborilmaydi: `.env`, `permissions.json`, `state/`, `.venv/`, ovoz yozuvlari va shaxsiy
hujjatlar. Ular .gitignore’da chiqarilgan; shaxsiy hujjatlarni repo ichiga ko‘chirmang.

## Texnik manbalar

- https://developers.openai.com/api/docs/guides/speech-to-text
- https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create
- https://github.com/resemble-ai/Resemblyzer

Windows o‘rnatuvchi `webrtcvad-wheels` ishlatadi va Resemblyzer’ni `--no-deps` bilan
o‘rnatadi. Kerakli bog‘liqliklar requirements-voice.txt’da ko‘rsatilgan; bu `webrtcvad`
C++ manba paketini Windows’da yig‘ish zaruratini chetlab o‘tadi.
