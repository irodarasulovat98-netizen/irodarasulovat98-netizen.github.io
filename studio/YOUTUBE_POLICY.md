# YouTube siyosati — har bir video va har bir harakat uchun majburiy qoidalar

Kanallar: **AI Nobody Told You** (@ainobodytoldyou1) va **Money Leaks** (@money_leaks-r7z).
Bu fayl YouTube'ning rasmiy qoidalarining o'z so'zimiz bilan yozilgan qisqa mazmuni va ulardan kelib chiqqan
ish qoidalarimiz. Rasmiy matnning o'zi ko'chirilmagan (u YouTube'ga tegishli). Qoidalar o'zgarishi mumkin, shuning uchun har oyda
quyidagi rasmiy sahifalarni qayta tekshiring.

Oxirgi tekshiruv: 2026-12-22.

## Rasmiy manbalar

| Mavzu | Havola |
|---|---|
| YouTube Partner Program (YPP) monetizatsiya qoidalari, shu jumladan "inauthentic content" | https://support.google.com/youtube/answer/1311392 |
| AI (GenAI) ishlatilganini oshkor qilish | https://support.google.com/youtube/answer/14328491 |
| "How this content was made" yorlig'i | https://support.google.com/youtube/answer/15447836 |
| Community Guidelines (umumiy qoidalar) | https://www.youtube.com/howyoutubeworks/policies/community-guidelines/ |
| Reklama uchun qulay kontent (advertiser-friendly) | https://support.google.com/youtube/answer/6162278 |
| Spam, aldovchi amaliyotlar va firibgarlik | https://support.google.com/youtube/answer/2801973 |
| Mualliflik huquqi | https://support.google.com/youtube/answer/2797466 |
| Thumbnail qoidalari | https://support.google.com/youtube/answer/9229980 |
| YouTube Privacy Policy (Google) | https://policies.google.com/privacy |
| YouTube API Services siyosati (bizning API loyihamiz uchun) | https://developers.google.com/youtube/terms/developer-policies |

## 1. Asosiy xavf: "inauthentic content" (2026-yil iyul yangilanishi)

YouTube 2025-yil iyulda "repetitious content" qoidasini aniqlashtirdi, 2026-yil iyulda esa uning nomini **"inauthentic content"** deb o'zgartirdi.
Monetizatsiyadan chiqariladigan 3 tur kontent:

1. **Umumiy, takroriy yoki shablon asosidagi** videolar: AI, CGI yoki bir xil shablon bilan ommaviy chiqarilgan, bir-biriga deyarli o'xshash videolar.
2. **Qoniqtirmaydigan yoki yoqimsiz** kontent: past sifatli, tomoshabinga qiymat bermaydigan videolar.
3. **Sezgir mavzularda gapiradigan AI personajlar.** Bizga tegishli: moliya ham "sezgir" mavzu hisoblanadi.

AI'dan foydalanishning **o'zi taqiqlanmagan**. G'oya, skript, thumbnail yoki montaj uchun AI ishlatish mumkin.
Jazo esa **kam ijodiy hissa qo'shilgan, bir xil qolipdagi ommaviy ishlab chiqarish** uchun beriladi. YPP sharti alohida baholanmaydi:
**butun kanal** ko'rib chiqiladi. Shuning uchun bitta takroriy seriya butun kanalning monetizatsiyasini olib qo'yishi mumkin.

## 2. AI'ni oshkor qilish

- Realistik ko'rinadigan AI kontent (haqiqiy odam, joy yoki voqeaga o'xshash) bo'lsa, yuklashda **"AI use"** belgilanadi.
  `yt_api.py upload` buni `containsSyntheticMedia: true` bilan avtomatik qiladi. Uni **o'chirmang**.
- Moliya mavzusi sezgir mavzu, shuning uchun ML videolarida yorliq yanada ko'zga ko'rinadigan bo'lishi mumkin. Bu normal holat.
- Yorliqning o'zi tavsiyalarga ham, monetizatsiyaga ham ta'sir qilmaydi. Yashirish esa jarimaga olib keladi.
- Haqiqiy odamning yuzi yoki ovozi **roziligisiz hech qachon** ishlatilmaydi.

## 3. Har bir video uchun majburiy qoidalar (publish oldidan tekshiruv)

Quyidagi bandlardan biri bajarilmasa, video **yuklanmaydi**.

### Original qiymat
- [ ] Videoda **aniq, tekshirilgan ma'lumot** bor: raqamlar, qadamlar, misollar. Faqat umumiy gaplar emas.
- [ ] Skript **shu video uchun yozilgan**. Avvalgi videoning so'zlari almashtirilgan nusxasi emas.
- [ ] Ichida kamida bitta **o'ziga xos element** bor: hisob-kitob, qiyoslash, real ekran yozuvi, hikoya yoki xulosa.
- [ ] Faktlar manbadan tekshirilgan. Moliyada "moliyaviy maslahat emas" degan eslatma bor, va'da yoki kafolat berilmaydi.

### Takrorlanmaslik ("bir xil shablon" xavfi)
- [ ] **Vizual uslub** oxirgi 5 ta videodan farq qiladi (`unique look` qoidasi, `factory/README.md`).
- [ ] **Thumbnail kompozitsiyasi** oldingilaridan farq qiladi. Bir xil "chap yozuv + o'ng rasm" qolipi qatorasiga ishlatilmaydi.
  Rang, joylashuv, shrift va obyekt har safar o'zgaradi.
- [ ] Sarlavha formulasi ketma-ket 3 videoda takrorlanmaydi.
- [ ] Bir video kanalga **ikki marta yuklanmaydi**. Takroriy yuklash "repetitive" signalidir.
- [ ] Bir kunda shablon bo'yicha ko'p video chiqarilmaydi. Sifat soni ustidan ustun.

### Inson hissasi
- [ ] Skriptni egasi ko'rib chiqadi yoki tasdiqlaydi. Rasmlar gapga mos ravishda chiziladi.
- [ ] Har bir AI klip tekshiriladi (yuz, qo'l, matn xatolari). Nuqsonli klip ishlatilmaydi.
- [ ] Ovoz kanalning doimiy ovozi (Kokoro: ML = af_heart, AI = am_adam), lekin har bir videoga intonatsiya va mood alohida beriladi.

### Reklamaga qulaylik va xavfsizlik
- [ ] Haqoratli so'z, zo'ravonlik, shok rasm, chalg'ituvchi da'vo ("kafolatlangan daromad" kabi) yo'q.
- [ ] Thumbnail va sarlavha video mazmuniga **to'g'ri keladi**. Clickbait bilan aldash spam hisoblanadi.
- [ ] Thumbnail'da yalang'ochlik, qon yoki shok effekt yo'q.

### Mualliflik huquqi
- [ ] Musiqa, rasm va b-roll faqat litsenziyali yoki o'zimiz yaratgan manbadan olinadi.
- [ ] Boshqa kanallarning videolari, logotiplari va brendlari ruxsatsiz ishlatilmaydi.
- [ ] YouTube siyosatining o'zi ham repoga to'liq ko'chirilmaydi, faqat havola va mazmuni yoziladi.

### Maxfiylik (Privacy)
- [ ] Hech bir videoda, repoda yoki tavsifda shaxsiy ma'lumot (email, telefon, token, kalit) yo'q.
- [ ] `~/.yt_token_*.json` va `~/.yt_client_secret.json` fayllari hech qachon commit qilinmaydi va chop etilmaydi.
- [ ] Egasining shaxsiy rasmlari va ovozi ommaviy repoga qo'yilmaydi.
- [ ] YouTube API ma'lumotlari faqat o'z kanallarimizni boshqarish uchun ishlatiladi (API Services siyosati).

## 4. Har bir harakat uchun qoidalar (kanalni boshqarish)

- Videoni o'chirish yoki almashtirish faqat egasining aniq ruxsati bilan qilinadi.
- Ommaviy o'zgartirishlar (masalan, barcha thumbnail'lar) avval 2–3 ta namunada ko'rsatiladi, keyin qo'llanadi.
- Qoidalarni chetlab o'tadigan hiylalar ishlatilmaydi: sun'iy ko'rishlar, layklar yoki izohlar, tag spam, chalg'ituvchi metadata.
- Kanallar orasida bir xil videoni qayta yuklash yo'q. TikTok va IG uchun esa qisqa teaser va havola ishlatiladi.

## 5. Hozirgi xavflar (2026-12-22 holati)

- **Money Leaks dublikatlari:** 2026-12-22 da o'chirildi (`xzargZ-_5kA`, `7ClIeMrQ40E`, `Wdz23oPbHCM`). Asl nusxalari qoldi. Tafsilotlar: `archive/README.md` (2026-12-22 da yana 20 ta o'chirildi, 6-bo'limga qarang).
- **DUDU KIDS (12 ta private video):** mavzusi kanalga mos emas. Fayllari GitHub Releases'ga saqlangach o'chiriladi.
- **Thumbnail'lar:** 2026-12-22 da yasalgan 19 ta muqova bir xil qolipda bo'lgani uchun egasi rad etdi. Ular ishlatilmaydi.
  Har bir video uchun alohida kompozitsiya yasaladi.
- **AI Shorts seriyasi:** "ChatGPT ... #shorts" seriyasi bir xil formulada. Keyingi shorts'larda format, uslub va hook almashtiriladi.

## 6. Doimiy audit

- `python3 factory/yt_audit.py` ikkala kanalni tekshiradi: dublikatlar, ommaviy yuklash, mavzuga mos bo'lmagan ochiq video va sarlavha qolipi.
  Skript faqat o'qiydi, hech narsani o'zgartirmaydi.
- `yt_queue.py` yuklashdan oldin kanalda shu sarlavha yoki tavsif bor-yo'qligini tekshiradi.
  Bor bo'lsa, video yuklanmaydi va `skipped_duplicate` deb belgilanadi.
- Audit har kuni avtomatik ishlaydi. Topilgan muammolar egasiga xabar qilinadi. O'chirish faqat egasining ruxsati bilan qilinadi.
- 2026-12-22: 20 ta dublikat o'chirildi (ML 8 ta, AI 12 ta: 3 ta ochiq va 9 ta rejalashtirilgan).
  Ularning meta-ma'lumotlari `archive/duplicates/metadata.json` faylida.

- 2026-12-23: egasining qarori bilan 83 ta videoning nomi 3 so'zli qisqa nomga almashtirildi. Har bir nom mazmunga mos, misol summalari kafolat kabi berilmagan. Eski nomlar: `archive/title_backup_2026-12-23.json`.

- 2026-12-24: egasining ruxsati bilan `o1xWnMaUKSA` o'chirildi. Bu "Creative Combinator | Siz meni qidirgandingiz" videosining erkak ovozli yopiq nusxasi edi, hech qachon ochiq bo'lmagan. Uning o'rniga ayol ovozli `GcIM_EH1YVA` ochiq turibdi. Fayli repoda saqlangan: `studio/videos/long/ai/ai_2026-12-25_creative_combinator.mp4`.

## Yuklash vaqti qoidasi (egasi, 2026-12-24)
- **Hech qachon ikki video bir vaqtda yuklanmaydi yoki chiqmaydi.** Bir kanalda ikki video orasida kamida 20 soat bo'ladi.
- **Qat'iy soat (masalan har kuni 06:00) ishlatilmaydi.** Har bir video o'z kuni va o'z daqiqasida chiqadi (:00 va :30 emas).
- Bir ishga tushirishda faqat bitta video "hozir" chiqadi, qolganlari kelajakka tarqatiladi.
- `yt_queue.py` buni avtomatik bajaradi (`spread_time`). Qo'lda yuklashda ham shu qoidaga amal qilinadi.

## 2026-12-24 tozalash (audit: `studio/AUDIT_2026-12-24.md`)
Hech narsa o'chirilmadi. Takroriylar faqat yopildi yoki unlisted qilindi, ular havola orqali ochiladi:
- **Rejadan olindi (private, saqlangan):** `_3_y4K0eHzg` Private Mode Timer, `FfAZNArYBGU` Don't Tap 👍, `HufbLiuBuLA` Never Tell Gemini.
- **Qayta vaqtlandi:** `BrFKludMYiE` 2026-12-29 02:17Z, `49YmIKOlPrA` 2027-01-01 03:41Z, `ppxE13kuAUU` 2027-01-04 01:52Z.
- **Unlisted (AI):** HN5VJtqA9yQ, FwqgQM5qB1c, 3Zd7GPcyCQY, zFaBRjeaC3g, V9UYlIRVvOM, 1NefeIIxJMk, iPyBfIN147E, 5GRg_VzDgpo, U39Ow8k4lhU.
- **Unlisted (ML):** SK1c-PivD9g, HsrGeA9YDxw, vGerv8z6n6E, onTUc4BTGk0.
- **Tavsifi alohida qayta yozildi:** 7 ta Shorts (2-dekabrda bir daqiqada chiqqanlar), 7 Silent Leaks, Still Paying This?.
- **Ish tartibi:** har bir kanalga haftasiga 1 ta uzun video va 2–3 ta Shorts. Har biri yangi mavzu, haqiqiy test yoki hisob-kitob va boshqa uslub bilan.

## 2026-12-27: "What If You Were…" seriyasi (egasining qarori)
- AI kanali "TOI" uslubidagi hikoyali seriyaga o'tdi: bosh qahramon robot, har kuni 1 qism (20 soatlik qoida saqlanadi).
- Bu seriyada ovoz am_adam emas: robot ovozi (Kokoro am_puck + robot effekti), egasi tasdiqlagan. Qoidalar: `studio/series/what_if_you_were/HERO.md`.
- Har qism yangi AI, yangi fakt, yangi qovun: bir xil qolip bo'lib qolmasligi uchun.
- Custom thumbnail API orqali qo'yilmaydi (403: kanal telefon orqali tasdiqlanmagan). Thumbnail qo'lda Studio'da qo'yiladi yoki kanal tasdiqlanadi.
- Ep1: `Cykt4TKOmLM`, 2026-12-27 ~20:20Z ochiq qilindi (egasi "hozir yukla" dedi).
- 2026-12-27: egasining aniq ruxsati bilan ("xozir creative combinatorni ochir", "tillar aralashib ketmasin") `GcIM_EH1YVA` "Creative Combinator | Siz meni qidirgandingiz" AI kanalidan o'chirildi: o'zbekcha video ingliz tilidagi kanalga mos emas. Fayli repoda saqlangan: `studio/videos/long/ai/ai_2026-12-25_creative_combinator_v2.mp4`.
- Qoida: AI va ML kanallari faqat ingliz tilida. O'zbekcha kontent (CC va boshqalar) bu kanallarga yuklanmaydi.

## 2026-12-29 — Ep1 Shorts (owner: "eng tez fursatda joyla, marry me bugun")
- Uploaded (AI channel, scheduled, 20 h apart): `y_KeCOE2tJM` "Will You Marry Me?" 2026-12-29 22:23Z · `SoS68UHVOuY` "What Do You Know About Me?" 2026-12-30 19:41Z · `zKtIxMdOz-g` "Cost a Lawyer $5,000" 2026-12-31 16:52Z.
- Marry-me could not go out right away: `BrFKludMYiE` went public 2026-12-29 02:17Z, so 22:23Z is the first slot that keeps the 20 h rule.
- Old videos moved later (owner approved): `ppxE13kuAUU` → 2027-01-08 03:17Z; `49YmIKOlPrA` (same lawyer topic as the Short) → 2027-01-11 02:38Z.
- YouTube rejects descriptions that contain `<` or `>` (invalidDescription).

## 2026-12-29 — Separate schedules (owner: "uzun videoni shorts jadvaliga aloqasi yoq, alohida jadval")
- The 20 h rule applies **within each track**: Shorts ↔ Shorts at least 20 h apart; long ↔ long at least 20 h apart.
- A Short and a long video may come out on the same day, but never at the same time: keep **at least 4 h** between them, with different random minutes.
