# قالب Remotion v3 — زاد في دقيقة

**إيه ده:** كود قالب الرندر الرسمي للقناة (Remotion + React + TypeScript). فيه المكوّنات (`src/components/`: الكارت، الطبقات، الكابشن، الحركة، الكروت) + `theme.ts` (الألوان والمقاسات) + `fonts.ts` (تحميل الخطوط) + `Root.tsx` و`Proof.tsx` و`index.ts`، والخطوط في `public/fonts/` والمؤثرات في `public/sfx/`، ومزيج الصوت في `mix.txt`.

**إزاي يتشغل:**
```bash
npm i
npx remotion render <composition> out.mp4
```

**الأرقام المقاسة:** **١٫٠ ثانية/فريم** على **نواة واحدة** · حلقة **٥٥ ثانية ≈ ٢٧ دقيقة** رندر.

**مكانه الرسمي هو الفولدر ده.** أي قالب في sandbox وكيل مش معتمد — الحكم في `Library/decisions-log.md`.

**ملاحظة:** مفيش `node_modules` هنا. `package.json` و`package-lock.json` موجودين زي ما الباني سابهم.
