import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {C} from '../theme';

// زخرفة ذهبية رقيقة (موشن جرافيك راقي — مش كرتوني)
export const Ornament: React.FC<{width?: number; color?: string}> = ({width = 260, color = C.gold}) => (
  <svg width={width} height={18} viewBox="0 0 260 18" fill="none">
    <line x1="0" y1="9" x2="98" y2="9" stroke={color} strokeWidth="1" opacity="0.55" />
    <line x1="162" y1="9" x2="260" y2="9" stroke={color} strokeWidth="1" opacity="0.55" />
    <path d="M130 2 L138 9 L130 16 L122 9 Z" stroke={color} strokeWidth="1.2" fill="none" />
    <circle cx="130" cy="9" r="1.6" fill={color} />
  </svg>
);

const Bell: React.FC<{size?: number; color?: string}> = ({size = 26, color = '#fff'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none">
    <path d="M12 3a6 6 0 0 0-6 6v3.5L4.5 16h15L18 12.5V9a6 6 0 0 0-6-6Z" stroke={color} strokeWidth="1.8" strokeLinejoin="round" />
    <path d="M9.8 19a2.3 2.3 0 0 0 4.4 0" stroke={color} strokeWidth="1.8" strokeLinecap="round" />
  </svg>
);

export const EndCard: React.FC<{
  from: number;
  to: number;
  channel: string;
  question: string;
  share: string;
  promise: string;
  clickAt: number;
}> = ({from, to, channel, question, share, promise, clickAt}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const local = frame - from;
  const len = to - from;
  if (local < 0 || local > len) return null;
  const s = spring({frame: local, fps, config: {damping: 200, mass: 0.8}});
  const fade = interpolate(local, [len - 15, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const clicked = frame >= clickAt;
  const btnBg = clicked ? C.ytPressed : C.yt;
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: C.endCard,
        opacity: fade,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 34,
        direction: 'rtl',
        padding: '0 60px',
      }}
    >
      {/* وهج ذهبي خافت */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: 'radial-gradient(ellipse at 50% 38%, rgba(232,193,90,0.13) 0%, rgba(232,193,90,0.04) 42%, rgba(0,0,0,0) 68%)',
        }}
      />
      <div style={{position: 'relative', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 34, transform: `translateY(${interpolate(s, [0, 1], [22, 0])}px)`}}>
        <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
          <div style={{fontFamily: 'NotoKufi', fontSize: 56, color: C.white}}>{channel}</div>
          <Ornament width={300} />
        </div>
        <div style={{fontFamily: 'CairoBold', fontSize: 54, lineHeight: 1.35, color: 'rgba(255,255,255,0.92)', textAlign: 'center', maxWidth: 880}}>
          {question}
        </div>
        <div
          style={{
            minWidth: 620,
            height: 104,
            borderRadius: 999,
            background: C.share,
            color: '#191510',
            fontFamily: 'CairoBlack',
            fontSize: 44,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 18px 44px rgba(217,179,74,0.28)',
          }}
        >
          {share}
        </div>
        <div style={{fontFamily: 'CairoBold', fontSize: 46, color: 'rgba(255,255,255,0.88)'}}>{promise}</div>
        <div
          style={{
            width: 460,
            height: 96,
            borderRadius: 20,
            background: btnBg,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 14,
            transition: 'background 0.2s',
          }}
        >
          <div style={{fontFamily: 'CairoBlack', fontSize: 44, color: '#fff'}}>{clicked ? 'تم الاشتراك ✓' : 'اشترك'}</div>
          {clicked ? <Bell /> : null}
        </div>
      </div>
    </div>
  );
};
