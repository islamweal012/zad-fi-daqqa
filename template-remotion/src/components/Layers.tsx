import React from 'react';
import {AbsoluteFill, OffthreadVideo, interpolate, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// لقطة خام + جراد «Dark Moody Gold» (بريف ٢٠ ديسمبر — بند ١)
export const Shot: React.FC<{
  src: string;
  zoomFrom?: number;
  zoomTo?: number;
  startFrom?: number;
}> = ({src, zoomFrom = 1, zoomTo = 1, startFrom = 0}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const scale = interpolate(frame, [0, durationInFrames - 1], [zoomFrom, zoomTo]);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <OffthreadVideo
        src={staticFile(src)}
        startFrom={startFrom}
        muted
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${scale})`,
          filter: 'brightness(0.90) contrast(1.14) saturate(0.80) sepia(0.14) hue-rotate(-6deg)',
        }}
      />
      {/* دفء + غمقان */}
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(30,19,6,0.34) 0%, rgba(22,15,6,0.20) 45%, rgba(12,9,4,0.36) 100%)',
          mixBlendMode: 'multiply',
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse at 50% 38%, rgba(232,193,90,0.16) 0%, rgba(232,193,90,0.05) 45%, rgba(0,0,0,0) 72%)',
          mixBlendMode: 'soft-light',
        }}
      />
    </AbsoluteFill>
  );
};

// فينييت ناعم
export const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 38%, rgba(0,0,0,0.28) 72%, rgba(0,0,0,0.62) 100%)',
    }}
  />
);

// حبيبات فيلم ٢–٣٪
const NOISE =
  "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='320' height='320'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/></filter><rect width='320' height='320' filter='url(%23n)' opacity='0.6'/></svg>\")";

export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.028}) => {
  const frame = useCurrentFrame();
  const dx = Math.floor(random(`gx${frame}`) * 60) - 30;
  const dy = Math.floor(random(`gy${frame}`) * 60) - 30;
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill
        style={{
          backgroundImage: NOISE,
          backgroundRepeat: 'repeat',
          backgroundPosition: `${dx}px ${dy}px`,
          opacity,
          mixBlendMode: 'overlay',
        }}
      />
    </AbsoluteFill>
  );
};

// تدرّج داكن سفلي بدل الـStroke الأسود (بند ١) — كمان بيغطي الكابشن المحروق في الكليب الأصلي
export const BottomScrim: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        'linear-gradient(180deg, rgba(10,8,5,0) 46%, rgba(10,8,5,0.35) 58%, rgba(10,8,5,0.88) 66%, rgba(10,8,5,1) 71%, rgba(10,8,5,1) 100%)',
    }}
  />
);

// تنظيف ركن علوي (اللوجو المحروق في الكليب) — Clean Plate موضعي
export const CornerClean: React.FC<{x: number; y: number; w: number; h: number}> = ({x, y, w, h}) => (
  <div
    style={{
      position: 'absolute',
      left: x - 90,
      top: y - 70,
      width: w + 180,
      height: h + 140,
      background:
        'radial-gradient(ellipse at 72% 34%, rgba(10,8,5,0.95) 0%, rgba(10,8,5,0.80) 32%, rgba(10,8,5,0.35) 58%, rgba(10,8,5,0) 76%)',
    }}
  />
);
