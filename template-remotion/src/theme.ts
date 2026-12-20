// زاد في دقيقة — توكنز القالب v3 (Cinema-Grade)
// كل رقم هنا مربوط بقرار في Library/decisions-log.md — التعليق جنبه بيقول أي قرار.
export const W = 1080;
export const H = 1920;
export const FPS = 30;
export const DUR = 300; // 10 ث بروفة

export const C = {
  gold: '#C9A227',      // قرار ٢٢٩ — ذهبي الهوية
  goldV3: '#E8C15A',    // بريف ٢٠ ديسمبر — تعارض مفتوح مع ٢٢٩/٢٣٣
  white: '#FFFFFF',
  card: '#191510',      // قرار ٢٢٩ — خلفية الكروت
  endCard: '#272727',   // قرار ٣١٣ — خلفية الكارت النهائي المحايدة
  share: '#D9B34A',     // قرار ٢٢٩ — زرار المشاركة
  yt: '#FF0000',        // قرار ٣٠٧ — أحمر قبل الضغط
  ytPressed: '#3A3A3A', // قرار ٣٠٧ — رمادي بعد الضغط
  fb: '#1173ED',
  ig1: '#F0A369',
  ig2: '#C13584',
  tt: '#0A0A0A',
};

export const SAFE = {top: 120, bottom: 120, side: 38};

// قرار ٢٦٢: آخر بيكسل كابشن ≤ ١٦٣٢. بريف ٢٠ ديسمبر: الكابشن في ٦٥–٧٢٪ من الارتفاع = ١٢٤٨–١٣٨٢.
export const CAPTION = {top: 1248, bottom: 1382, size: 78};

// قرار ٢٣٧: مركز ١٢٥٠ · حد سفلي ١٤٢٥ · أقصى عرض ٩٦٠
export const HADITH = {centerY: 1250, bottom: 1425, maxWidth: 960};

// قرار ٢٨٣: ١٥٠px @ x540/y134 · بريف ٢٠ ديسمبر: أصغر كعلامة مائية ٦٥–٧٠٪ جوه المنطقة الآمنة
export const LOGO = {size: 96, cx: 540, cy: 176, opacity: 0.68};

// قرار ٢٣٢ · ٢٨٧: y=1785–1792 · الشريط بيقف عند x=960
export const PROGRESS = {y: 1785, h: 8, maxW: 960};

// بريف ٢٠ ديسمبر: كبسولة اسم الشيخ فوق الكابشن
export const CAPSULE = {top: 1150, h: 76};
