import type { PhotoDraft } from './photo-draft';
import { useState } from 'react';
import { View } from 'react-native';
import { BoardView } from '@/features/game/components/board/board-view';
import { fitBoardToViewport } from '@/features/game/hooks/use-board-dimensions';
import { createPositionState } from '@/lib/game/create-position';

function noop() {}

/** The same board as the editor, so orientation and color corrections are visible. */
export function PhotoReconstructed({ draft, point, onPoint }: { draft: PhotoDraft; point: number | null; onPoint: (point: number) => void }) {
  const [width, setWidth] = useState(280);
  const state = createPositionState();
  state.points = draft.points;
  state.bar = draft.bar;
  const dimensions = fitBoardToViewport(width, 300, { checkerCap: 30 });
  return (
    <View
      onLayout={(event) => {
      // A hidden review stays mounted while adjusting the crop.
        if (event.nativeEvent.layout.width > 0)
          setWidth(event.nativeEvent.layout.width);
      }}
      testID="photo-reconstructed"
      style={{ alignItems: 'center' }}
    >
      <BoardView state={state} dimensions={dimensions} boardPresentation previewTarget={null} moveAnimation={null} onPointPress={onPoint} onPointPressIn={noop} onPointPressOut={noop} onBarPress={noop} onBearOffPress={noop} interactionEnabled editMode emphasisPoints={point ? new Set([point]) : undefined} isReviewing aidsOverride={{ showMoveHints: false, showDirectionOverlay: false, showPointNumbers: true }} />
    </View>
  );
}
