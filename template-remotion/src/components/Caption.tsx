import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, CAPTION} from '../theme';
import {CAPTION_BAND_STYLE} from './Cards';

// كابشن عربي RTL · كلمة القوة الواحدة ذهبي #E8C15A بحركة Spring (بند ٣)
export const Caption: React.FC<{text: string; power: string; from: number; to: number}> = ({text, power, from, to}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const local = frame - from;
  const len = to - from;
  if (local < 0 || local > len) return null;
  const words = text.split(' ');
  const out = interpolate(local, [len - 5, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const s = spring({frame: local, fps, config: {damping: 12, mass: 0.55, stiffness: 140}});
  return (
    <div style={{...CAPTION_BAND_STYLE, opacity: out, direction: 'rtl'}}>
      <div style={{display: 'flex', flexDirection: 'row', gap: 18, alignItems: 'baseline', justifyContent: 'center'}}>
        {words.map((w, i) => {
          const isPower = w === power;
          return (
            <span
              key={i}
              style={{
                fontFamily: 'CairoBlack',
                fontSize: CAPTION.size,
                lineHeight: 1.05,
                color: isPower ? C.goldV3 : C.white,
                display: 'inline-block',
                transform: isPower ? `scale(${interpolate(s, [0, 1], [0.86, 1])})` : undefined,
                textShadow: isPower
                  ? '0 0 26px rgba(232,193,90,0.55), 0 3px 14px rgba(0,0,0,0.75)'
                  : '0 3px 14px rgba(0,0,0,0.72)',
              }}
            >
              {w}
            </span>
          );
        })}
      </div>
    </div>
  );
};
