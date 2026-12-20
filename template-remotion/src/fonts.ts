import {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

const FACES = [
  {family: 'CairoBold', file: 'fonts/Cairo-Bold.ttf', weight: '700'},
  {family: 'CairoBlack', file: 'fonts/Cairo-Black.ttf', weight: '900'},
  {family: 'Amiri', file: 'fonts/Amiri-Regular.ttf', weight: '400'},
  {family: 'Scheherazade', file: 'fonts/ScheherazadeNew-Regular.ttf', weight: '400'},
  {family: 'NotoKufi', file: 'fonts/NotoKufiArabic-Bold.ttf', weight: '700'},
  {family: 'IBMPlexAr', file: 'fonts/IBMPlexSansArabic-Bold.ttf', weight: '700'},
];

export const useFonts = () => {
  const [handle] = useState(() => delayRender('تحميل خطوط القالب'));
  useEffect(() => {
    const css = FACES.map(
      (f) => `@font-face{font-family:'${f.family}';src:url('${staticFile(f.file)}') format('truetype');font-weight:${f.weight};font-style:normal;font-display:block;}`
    ).join('\n');
    const style = document.createElement('style');
    style.textContent = css;
    document.head.appendChild(style);
    Promise.all(FACES.map((f) => document.fonts.load(`${f.weight} 80px '${f.family}'`)))
      .then(() => document.fonts.ready)
      .then(() => continueRender(handle))
      .catch(() => continueRender(handle));
  }, [handle]);
};
