# "Rangli qalam" uslubi (qo'lda chizilgan) — egasi tasdiqlagan, 2026-12-24

Birinchi marta ishlatilgan joy: Creative Combinator reeli (`studio/videos/instagram/ig_2026-12-25_cc_qidiring_v2.mp4`).
Egasi bu uslubni kanallarimizda (AI Nobody Told You, Money Leaks, Instagram) kerak bo'lganda ishlatish uchun saqlab qo'yishni so'radi.

## Ko'rinishi
- Krem rangli, teksturali qog'ozdagi rangli qalam va marker chizmasi. Qalam izlari va shtrixlari ko'rinib turadi.
- Ranglar cheklangan: binafsha, sariq, marjon (coral). Chiziqlar erkin, ertak kitobidagi eskizlarga o'xshaydi.
- Kadrning tepasi bo'sh qoldiriladi: u yerga qo'lyozma matn yoziladi.

## Rasm prompti (WaveSpeed `wavespeed-ai/z-image/turbo`, 9:16 uchun `864*1536`, 16:9 uchun `1536*864`)
Sahna tavsifidan keyin quyidagi qo'shimchani aynan shunday qo'shing:

```
, hand-drawn illustration, colored pencil and ink marker sketch on cream textured paper, visible pencil strokes and hatching, warm limited palette of purple, yellow and coral, loose expressive linework, storybook sketchbook style, plenty of empty paper space at the top for handwriting, no text, no letters, no logos
```

Misol sahnalar: telefon ushlab o'tirgan qiz va yonida lupa; qo'lda telefon va bo'sh qidiruv qatori; ichidan yorug'lik chiqib turgan sandiq.

## Animatsiya (`sketch_reel_template.html` shabloni)
- **Rasm "chizilib" chiqadi:** doira shaklida ochiladi, kulrangdan rangliga o'tadi (`sketch()`).
- **Matn qo'lyozmadek yoziladi:** Google Fonts'dagi **Caveat 700** shrifti, binafsha `#3b1a6e`, chapdan o'ngga ochiladi (`write()`).
  Muhim so'z ostiga sariq marker chiziladi (`.mark`).
- **Marjon rang `#e0475b` dagi qalam chiziqlari** (strelka, aylana, tag chiziq) asta chiziladi (`draw()`, SVG stroke-dashoffset).
- **Fon:** `#f3ecdf`. Oxirgi kadr toza qog'oz bo'lib, unda katta qo'lyozma xulosa yoziladi.
- **Render:** `rend.js`-ga o'xshagan Playwright kadrma-kadr render, 30 fps, keyin ffmpeg.

## Qoidalar
- Har bir video uchun sahnalar **yangidan** chiziladi: rasmlar qayta ishlatilmaydi ("inauthentic content" qoidasi).
  Faqat uslub bir xil qoladi, kompozitsiya va ranglar urg'usi o'zgaradi.
- Bir kanalda bu uslub ketma-ket ikki videoda ishlatilmaydi (`unique look` qoidasi). Uni `looks` ro'yxatiga `sketch` deb qo'shish mumkin.
- Matndagi joy, raqam yoki havola chizmadagi obyektga aniq joylashtiriladi (masalan, qidiruv qatorining ichiga) va previewda tekshiriladi.
- Qahramon kerak bo'lsa, u xayoliy odam bo'ladi. Haqiqiy odamlarning yuzi ishlatilmaydi.
