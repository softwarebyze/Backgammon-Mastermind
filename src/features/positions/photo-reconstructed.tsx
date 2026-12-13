import type { PhotoDraft } from './photo-draft';
import { useState } from 'react';
import { View } from 'react-native';
import { POINT_NUMBER_RAIL } from '@/features/game/board-point-layout';
import { BoardView } from '@/features/game/components/board/board-view';
import { fitBoardToViewport } from '@/features/game/hooks/use-board-dimensions';
import { createPositionState } from '@/lib/game/create-position';

function noop() {}

/** The same board as the editor, so orientation and color corrections are visible. */
export function PhotoReconstructed({ draft, point, onPoint, onBar, fitHeight }: { fitHeight?: boolean; draft: PhotoDraft; point: number | null; onPoint: (point: number) => void; onBar: () => void }) {
  const [size, setSize] = useState({ width: 280, height: 340 });
  const state = createPositionState();
  state.points = draft.points;
  state.bar = draft.bar;
  const dimensions = fitBoardToViewport(size.width, fitHeight ? Math.min(300, size.height - 2 * POINT_NUMBER_RAIL) : 300, { checkerCap: 30 });
  return (
    <View
      onLayout={(event) => {
        // A hidden review stays mounted while adjusting the crop.
        const { width, height } = event.nativeEvent.layout;
        if (width > 0 && height > 0)
          setSize({ width, height });
      }}
      testID="photo-reconstructed"
      style={{ alignItems: 'center', flex: fitHeight ? 1 : undefined }}
    >
      <BoardView state={state} dimensions={dimensions} boardPresentation previewTarget={null} moveAnimation={null} onPointPress={onPoint} onPointPressIn={noop} onPointPressOut={noop} onBarPress={onBar} onBearOffPress={noop} interactionEnabled editMode emphasisPoints={point ? new Set([point]) : undefined} isReviewing aidsOverride={{ showMoveHints: false, showDirectionOverlay: false, showPointNumbers: true }} />
    </View>
  );
}
