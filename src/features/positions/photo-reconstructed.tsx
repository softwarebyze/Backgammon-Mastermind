import type { ReactNode } from 'react';
import type { PhotoDraft } from './photo-draft';
import type { BoardDimensions } from '@/features/game/hooks/use-board-dimensions';
import { View } from 'react-native';
import { BoardView } from '@/features/game/components/board/board-view';
import { createPositionState } from '@/lib/game/create-position';

function noop() {}

/** The same board as the editor, so orientation and color corrections are visible. */
export function PhotoReconstructed({ draft, point, onPoint, onBar, dimensions, layer }: { dimensions: BoardDimensions; layer: ReactNode; draft: PhotoDraft; point: number | null; onPoint: (point: number) => void; onBar: () => void }) {
  const state = createPositionState();
  state.points = draft.points;
  state.bar = draft.bar;
  return (
    <View testID="photo-reconstructed" style={{ width: dimensions.boardOuterWidth, alignSelf: 'center' }}>
      <BoardView state={state} dimensions={dimensions} boardPresentation previewTarget={null} moveAnimation={null} onPointPress={onPoint} onPointPressIn={noop} onPointPressOut={noop} onBarPress={onBar} onBearOffPress={noop} interactionEnabled editMode emphasisPoints={point ? new Set([point]) : undefined} isReviewing aidsOverride={{ showMoveHints: false, showDirectionOverlay: false, showPointNumbers: true }} />
      {layer}
    </View>
  );
}
