import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, CAPSULE, CAPTION, HADITH, W} from '../theme';

// بطاقة الهوك الزجاجية (بند ٣) — ٢٫٨ ث
export const HookCard: React.FC<{text: string; from: number; to: number}> = ({text, from, to}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const local = frame - from;
  const len = to - from;
  if (local < 0 || local > len) return null;
  const s = spring({frame: local, fps, config: {damping: 200, mass: 0.7}});
  const out = interpolate(local, [len - 8, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div
      style={{
        position: 'absolute',
        left: 60,
        right: 60,
        top: 620,
        opacity: out,
        transform: `translateY(${interpolate(s, [0, 1], [26, 0])}px) scale(${interpolate(s, [0, 1], [0.94, 1])})`,
        borderRadius: 30,
        padding: '44px 40px',
        background: 'rgba(25,21,16,0.74)',
        backdropFilter: 'blur(20px) saturate(1.1)',
        WebkitBackdropFilter: 'blur(20px) saturate(1.1)',
        border: '1px solid rgba(201,162,39,0.55)',
        boxShadow: '0 30px 80px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)',
        textAlign: 'center',
        direction: 'rtl',
      }}
    >
      <div style={{fontFamily: 'CairoBlack', fontSize: 92, lineHeight: 1.18, color: C.white}}>{text}</div>
    </div>
  );
};

// كبسولة اسم الشيخ (بند ٢) — زجاجية فوق الكابشن، ٣–٤ ث وبعدها تختفي بنعومة
export const NameCapsule: React.FC<{name: string; from: number; to: number}> = ({name, from, to}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const local = frame - from;
  const len = to - from;
  if (local < 0 || local > len) return null;
  const s = spring({frame: local, fps, config: {damping: 200, mass: 0.6}});
  const out = interpolate(local, [len - 12, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div
      style={{
        position: 'absolute',
        top: CAPSULE.top,
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        opacity: out,
        transform: `translateY(${interpolate(s, [0, 1], [14, 0])}px) scale(${interpolate(s, [0, 1], [0.95, 1])})`,
      }}
    >
      <div
        style={{
          height: CAPSULE.h,
          display: 'flex',
          alignItems: 'center',
          gap: 14,
          padding: '0 34px',
          borderRadius: 999,
          background: 'rgba(25,21,16,0.52)',
          backdropFilter: 'blur(16px)',
          WebkitBackdropFilter: 'blur(16px)',
          border: '1px solid rgba(232,193,90,0.38)',
          boxShadow: '0 12px 34px rgba(0,0,0,0.45)',
          direction: 'rtl',
        }}
      >
        <div style={{width: 8, height: 8, borderRadius: 999, background: C.goldV3, boxShadow: `0 0 10px ${C.goldV3}`}} />
        <div style={{fontFamily: 'CairoBold', fontSize: 40, color: C.white, whiteSpace: 'nowrap'}}>{name}</div>
      </div>
    </div>
  );
};

// كارت الحديث (بند ٣) — Amiri مشكّل · السطر المنطوق ١٠٠٪ والباقي ٣٥٪ · بدون كابشن سفلي
export const HadithCard: React.FC<{
  lines: string[];
  spokenLine: number;
  source: string;
  from: number;
  to: number;
}> = ({lines, spokenLine, source, from, to}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const local = frame - from;
  const len = to - from;
  if (local < 0 || local > len) return null;
  const s = spring({frame: local, fps, config: {damping: 200, mass: 0.7}});
  const out = interpolate(local, [len - 10, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div
      style={{
        position: 'absolute',
        bottom: 1920 - HADITH.bottom,
        left: (W - HADITH.maxWidth) / 2,
        width: HADITH.maxWidth,
        opacity: out,
        transform: `translateY(${interpolate(s, [0, 1], [18, 0])}px) scale(${interpolate(s, [0, 1], [0.96, 1])})`,
        background: 'rgba(25,21,16,0.92)',
        border: `1px solid ${C.gold}`,
        borderRadius: 22,
        padding: '34px 38px 26px',
        direction: 'rtl',
        textAlign: 'center',
        boxShadow: '0 26px 70px rgba(0,0,0,0.6)',
      }}
    >
      {lines.map((l, i) => (
        <div
          key={i}
          style={{
            fontFamily: 'Scheherazade',
            fontSize: 72,
            lineHeight: 1.55,
            color: C.white,
            opacity: i === spokenLine ? 1 : 0.35,
            textShadow: i === spokenLine ? `0 0 24px rgba(232,193,90,0.35)` : 'none',
          }}
        >
          {l}
        </div>
      ))}
      <div style={{marginTop: 12, fontFamily: 'Scheherazade', fontSize: 44, color: C.gold, opacity: 0.95}}>{source}</div>
    </div>
  );
};

export const CAPTION_BAND_STYLE: React.CSSProperties = {
  position: 'absolute',
  top: CAPTION.top,
  height: CAPTION.bottom - CAPTION.top,
  left: 0,
  right: 0,
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
};
