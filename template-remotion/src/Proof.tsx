import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {useFonts} from './fonts';
import {BottomScrim, CornerClean, Grain, Shot, Vignette} from './components/Layers';
import {LogoWatermark, ProgressBar} from './components/Chrome';
import {HookCard, NameCapsule, HadithCard} from './components/Cards';
import {Caption} from './components/Caption';
import {EndCard} from './components/EndCard';
import {StageStrip, TransitionFX, useTransitionBlur} from './components/Motion';
import {TIMELINE as T} from './data/proof';

export const ZadProof: React.FC = () => {
  useFonts();
  const frame = useCurrentFrame();
  const cuts = [150, 210]; // ٥٫٠ ث (شيخ → B-roll) · ٧٫٠ ث (→ كارت النهاية)
  const {blur, scale} = useTransitionBlur(cuts, 8);
  const inEndCard = frame >= 210;

  return (
    <AbsoluteFill style={{backgroundColor: '#0b0906'}}>
      {/* لقطة الشيخ — زووم ٣٪ بطيء */}
      <Sequence from={0} durationInFrames={150}>
        <div style={{position: 'absolute', inset: 0, filter: `blur(${blur}px)`, transform: `scale(${scale})`}}>
          <Shot src="media/sheikh.mp4" zoomFrom={1.0} zoomTo={1.03} />
        </div>
      </Sequence>

      {/* B-roll — drift بطيء */}
      <Sequence from={150} durationInFrames={60}>
        <div style={{position: 'absolute', inset: 0, filter: `blur(${blur}px)`, transform: `scale(${scale})`}}>
          <Shot src="media/broll.mp4" zoomFrom={1.05} zoomTo={1.0} />
        </div>
      </Sequence>

      {/* طبقات الجراد */}
      <BottomScrim />
      <Vignette />
      <Grain opacity={0.028} />
      <CornerClean x={900} y={0} w={180} h={78} />

      {!inEndCard ? (
        <>
          <StageStrip total={4} active={Math.min(3, Math.floor(frame / 55))} />
          <LogoWatermark />
          <ProgressBar />
        </>
      ) : null}

      <HookCard text={T.hook.text} from={T.hook.from} to={T.hook.to} />
      <NameCapsule name={T.capsule.name} from={T.capsule.from} to={T.capsule.to} />
      {T.captions.map((c, i) => (
        <Caption key={i} text={c.text} power={c.power} from={c.from} to={c.to} />
      ))}
      <HadithCard
        lines={T.hadith.lines}
        spokenLine={T.hadith.spokenLine}
        source={T.hadith.source}
        from={T.hadith.from}
        to={T.hadith.to}
      />
      <EndCard
        from={T.endcard.from}
        to={T.endcard.to}
        channel={T.endcard.channel}
        question={T.endcard.question}
        share={T.endcard.share}
        promise={T.endcard.promise}
        clickAt={T.endcard.clickAt}
      />

      <TransitionFX cuts={cuts} window={9} />
    </AbsoluteFill>
  );
};
