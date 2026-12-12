import type { BoardObservation, ImagePoint, PixelImage } from '@/lib/board-vision/types';
import { useState } from 'react';
import { Image, Platform, Pressable, View } from 'react-native';
import Svg, { Circle, Ellipse, Line, Polyline, Text as SvgText } from 'react-native-svg';
import { boardBarGuides, photoPointAtBrowserTap, photoPointAtTap } from '@/lib/board-vision/geometry';
import { translate } from '@/lib/i18n';
import { photoStyles } from './photo-styles';

const cornerNames = ['top-left', 'top-right', 'bottom-right', 'bottom-left'];

export function PhotoPreview({ uri, image, corners, barRatio, observation, selectedCorner, busy, onCorner }: {
  uri: string;
  image: PixelImage;
  corners: ImagePoint[];
  barRatio: number;
  observation: BoardObservation | null;
  selectedCorner: number | null;
  busy: boolean;
  onCorner: (point: ImagePoint) => void;
}) {
  const [layout, setLayout] = useState({ width: 0, height: 0 });
  return (
    <Pressable
      testID="photo-preview"
      accessibilityRole="button"
      accessibilityLabel={translate('positions.photo.mark_corners')}
      disabled={!!observation || busy}
      onLayout={event => setLayout(event.nativeEvent.layout)}
      onPress={(event) => {
        if (Platform.OS === 'web') {
          // React Native Web forwards a click, which has clientX/Y instead of locationX/Y.
          const click = event.nativeEvent as unknown as MouseEvent;
          if (click.detail === 0)
            return;
          const target = event.currentTarget as unknown as HTMLElement;
          const point = photoPointAtBrowserTap({ x: click.clientX, y: click.clientY }, target.getBoundingClientRect(), image);
          if (point)
            onCorner(point);
          return;
        }
        const point = photoPointAtTap({ x: event.nativeEvent.locationX, y: event.nativeEvent.locationY }, layout, image);
        if (point)
          onCorner(point);
      }}
      style={[photoStyles.image, { aspectRatio: image.width / image.height }]}
    >
      <View style={photoStyles.overlay} pointerEvents="none">
        <Image source={{ uri }} style={photoStyles.overlay} resizeMode="stretch" accessible={false} />
        <View style={[photoStyles.overlay, photoStyles.guides]}>
          <Svg width="100%" height="100%" viewBox={`0 0 ${image.width} ${image.height}`}>
            <Polyline points={[...corners, ...(corners.length === 4 ? [corners[0]!] : [])].map(p => `${p.x},${p.y}`).join(' ')} fill="none" stroke="#FFC566" strokeWidth={3 * image.width / 400} />
            {boardBarGuides(corners, barRatio).map(([start, end]) => (
              <Line key={`${start.x}:${end.x}`} x1={start.x} y1={start.y} x2={end.x} y2={end.y} stroke="#FFC566" strokeWidth={2 * image.width / 400} strokeDasharray={`${6 * image.width / 400},${4 * image.width / 400}`} />
            ))}
            {corners.map((point, index) => (
              <Circle key={cornerNames[index]} cx={point.x} cy={point.y} r={8 * image.width / 400} fill={index === selectedCorner ? '#FFFFFF' : '#FFC566'} stroke="#1E0C02" strokeWidth={2 * image.width / 400} />
            ))}
            {corners.map((point, index) => (
              <SvgText key={`label-${cornerNames[index]}`} x={point.x} y={point.y + 3.5 * image.width / 400} textAnchor="middle" fill="#1E0C02" fontSize={11 * image.width / 400} fontWeight="bold">{index + 1}</SvgText>
            ))}
            {observation?.checkers.map(checker => (
              <Ellipse key={`${checker.center.x}:${checker.center.y}`} cx={checker.center.x} cy={checker.center.y} rx={checker.radiusX} ry={checker.radiusY} fill="none" stroke="#58D6B3" strokeWidth={2 * image.width / 400} />
            ))}
          </Svg>
        </View>
      </View>
    </Pressable>
  );
}
