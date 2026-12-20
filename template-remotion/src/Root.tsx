import React from 'react';
import {Composition} from 'remotion';
import {ZadProof} from './Proof';
import {DUR, FPS, H, W} from './theme';

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="ZadProof" component={ZadProof} durationInFrames={DUR} fps={FPS} width={W} height={H} />
  </>
);
