import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {C} from '../theme';

// شريط مراحل علوي انسيابي (جوه المنطقة الآمنة)
export const StageStrip: React.FC<{total: number; active: number}> = ({total, active}) => (
  <div style={{position: 'absolute', top: 126, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 10}}>
    {Array.from({length: total}).map((_, i) => (
      <div
        key={i}
        style={{
          width: i === active ? 96 : 34,
          height: 4,
          borderRadius: 999,
          background: i <= active ? C.goldV3 : 'rgba(255,255,255,0.22)',
          boxShadow: i === active ? `0 0 12px ${C.goldV3}` : 'none',
        }}
      />
    ))}
  </div>
);

// Light Leak دافئ + Whip blur — تنقل سينمائي بدون قطع جاف
export const TransitionFX: React.FC<{cuts: number[]; window?: number}> = ({cuts, window = 9}) => {
  const frame = useCurrentFrame();
  let env = 0;
  for (const c of cuts) {
    const d = Math.abs(frame - c);
    if (d < window) env = Math.max(env, 1 - d / window);
  }
  if (env <= 0) return null;
  const dir = frame % 2 === 0 ? 1 : -1;
  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          opacity: env * 0.30,
          background: `linear-gradient(${dir > 0 ? 100 : 260}deg, rgba(232,193,90,0) 30%, rgba(255,214,140,0.55) 50%, rgba(232,193,90,0) 70%)`,
          mixBlendMode: 'screen',
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          opacity: env * 0.20,
          background: 'radial-gradient(ellipse at 50% 45%, rgba(255,225,170,0.5) 0%, rgba(255,225,170,0) 62%)',
          mixBlendMode: 'screen',
        }}
      />
    </div>
  );
};

export const useTransitionBlur = (cuts: number[], window = 8) => {
  const frame = useCurrentFrame();
  let env = 0;
  for (const c of cuts) {
    const d = Math.abs(frame - c);
    if (d < window) env = Math.max(env, 1 - d / window);
  }
  return {blur: env * 9, scale: 1 + env * 0.03};
};
