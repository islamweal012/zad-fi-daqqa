import React from 'react';
import {Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, LOGO, PROGRESS, W} from '../theme';

// علامة مائية (بند ٢) — ٩٦px · ٦٨٪ · جوه المنطقة الآمنة · بتختفي على الكارت
export const LogoWatermark: React.FC<{opacity?: number}> = ({opacity = LOGO.opacity}) => (
  <div
    style={{
      position: 'absolute',
      left: LOGO.cx - LOGO.size / 2,
      top: LOGO.cy - LOGO.size / 2,
      width: LOGO.size,
      height: LOGO.size,
      opacity,
    }}
  >
    <Img src={staticFile('media/logo.png')} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
  </div>
);

// شريط تقدم (قرار ٢٣٢ · ٢٨٧) — بيقف عند ٩٦٠px
export const ProgressBar: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const p = Math.min(1, frame / durationInFrames);
  return (
    <div style={{position: 'absolute', left: 0, top: PROGRESS.y, width: PROGRESS.maxW, height: PROGRESS.h}}>
      <div
        style={{
          width: `${p * 100}%`,
          height: '100%',
          background: `linear-gradient(90deg, ${C.gold}, ${C.goldV3})`,
          boxShadow: '0 0 12px rgba(201,162,39,0.5)',
        }}
      />
      <div style={{position: 'absolute', left: 0, top: 0, width: W - PROGRESS.maxW, height: 1}} />
    </div>
  );
};
