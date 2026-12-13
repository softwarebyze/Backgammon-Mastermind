import type { PhotoDraft } from './photo-draft';
import type { Details } from '@/lib/board-vision/photo-details';
import type { BoardCalibration, BoardObservation, ImagePoint } from '@/lib/board-vision/types';
import type { Position } from '@/lib/positions/position';
import { Pressable } from 'react-native';
import { Text } from '@/components/ui/text';
import { GAME_PALETTE as palette } from '@/features/game/game-palette';
import { boardProjection } from '@/lib/board-vision/geometry';
import { translate } from '@/lib/i18n';
import { interFont } from '@/lib/ui/fonts';

export type Markers = {
  observation: BoardObservation;
  draft: PhotoDraft;
  mapping: number[];
  swapped: boolean;
  selectBar: () => void;
  point: number | null;
  select: (point: number) => void;
  details: Details;
  dice: Position['dice'];
  edit: (field: 'dice' | 'cube') => void;
};

function markerPositions(crop: BoardCalibration, markers: Markers) {
  const project = boardProjection(crop.corners);
  return markers.mapping.slice(1).map((point, index) => {
    const raw = index + 1;
    const column = raw > 12 ? raw - 13 : 12 - raw;
    const u = (column + 0.5) * (1 - crop.barRatio) / 12 + (column >= 6 ? crop.barRatio : 0);
    const anchor = project(u, raw > 12 ? 0.043 : 0.957);
    const disks = markers.observation.checkers.filter(c => c.point === raw);
    const closest = disks.sort((a, b) => distance(a.center, anchor) - distance(b.center, anchor))[0];
    return { point, anchor: closest?.center ?? anchor, stack: markers.draft.points[point]! };
  });
}
function distance(p: ImagePoint, q: ImagePoint) {
  return Math.hypot(p.x - q.x, p.y - q.y);
}
export function PhotoMarkers({ markers, scale, crop}: { markers: Markers; scale: number; crop: BoardCalibration }) {
  const { details, dice } = markers;
  const project = boardProjection(crop.corners);
  const width = Math.min(distance(crop.corners[0], crop.corners[1]), distance(crop.corners[2], crop.corners[3]));
  const size = Math.max(16, Math.min(32, width * scale * (1 - crop.barRatio) / 13));
  const badge = (center: ImagePoint, content: string, field: 'dice' | 'cube') => (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`${translate(field === 'dice' ? 'positions.dice' : 'positions.cube')} ${content}`}
      testID={`photo-tag-${field}`}
      hitSlop={7}
      onPress={() => markers.edit(field)}
      style={{ position: 'absolute', left: center.x * scale - 19, top: center.y * scale - 33, minWidth: 38, paddingHorizontal: 4, height: 22, alignItems: 'center', justifyContent: 'center', backgroundColor: field === 'dice' ? '#ffcc73' : '#235bb0', borderColor: '#fff8', borderWidth: 1, borderRadius: 6 }}
    >
      <Text style={{ color: field === 'dice' ? palette.bg : 'white', fontSize: 13, ...interFont('semibold') }}>{content}</Text>
    </Pressable>
  );
  return (
    <>
      {markerPositions(crop, markers).map(({ point, anchor, stack }) => {
        const selected = point === markers.point;
        const dark = stack.player === 'black';
        const conflict = markers.draft.conflicts?.includes(point);
        if (!stack.count && markers.point === null && !conflict)
          return null;
        return (
          <Pressable
            key={point}
            testID={`photo-stack-${point}`}
            accessibilityRole="button"
            accessibilityLabel={[translate('positions.photo.point', { point }), stack.player ? translate(`positions.photo.${stack.player}`) : '', stack.count].join(' ')}
            onPress={() => markers.select(point)}
            hitSlop={{ top: 7, bottom: 7, left: 1, right: 1 }}
            style={{ position: 'absolute', left: anchor.x * scale - size / 2, top: anchor.y * scale - size / 2, width: size, height: size, borderRadius: size / 2, alignItems: 'center', justifyContent: 'center', backgroundColor: selected || conflict ? '#ffac53' : !stack.count ? '#20170988' : dark ? '#192339' : '#fffaf0', borderWidth: 1.5, borderColor: dark || !stack.count ? '#f7e8d1' : '#382317' }}
          >
            <Text maxFontSizeMultiplier={1.2} style={{ fontSize: size * (stack.count > 9 ? 0.43 : 0.59), ...interFont('semibold'), color: (dark || !stack.count) && !selected && !conflict ? 'white' : '#201709' }}>{conflict ? '!' : stack.count || '+'}</Text>
          </Pressable>
        );
      })}
      {(['black', 'white'] as const).map((side) => {
        const count = markers.draft.bar[side];
        if (!count)
          return null;
        const source = markers.swapped ? (side === 'white' ? 'black' : 'white') : side;
        const found = markers.observation.checkers.find(c => c.point === `${source}-bar`);
        const anchor = found?.center ?? project(0.5, source === 'black' ? 0.33 : 0.67);
        return (
          <Pressable
            key={side}
            testID={`photo-bar-marker-${side}`}
            accessibilityRole="button"
            accessibilityLabel={`${translate(`positions.photo.bar_${side}`)} ${count}`}
            onPress={markers.selectBar}
            hitSlop={8}
            style={{ position: 'absolute', left: anchor.x * scale - 11, top: anchor.y * scale - 11, backgroundColor: side === 'white' ? 'white' : '#192339', borderRadius: 11, width: 22, height: 22, borderWidth: 1, borderColor: palette.accent, alignItems: 'center', justifyContent: 'center' }}
          >
            <Text style={{ color: side === 'white' ? palette.bg : 'white' }}>{count}</Text>
          </Pressable>
        );
      })}
      {details.dice && dice[0] > 0 && dice[1] > 0 && badge({ x: (details.dice[0].x + details.dice[1].x) / 2, y: Math.min(...details.dice.map(d => d.y)) }, dice.join('  '), 'dice')}
      {details.cube && badge(details.cube, String(details.cube.value), 'cube')}
    </>
  );
}
