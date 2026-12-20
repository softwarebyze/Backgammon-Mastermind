import type { GestureResponderEvent } from 'react-native';
import type { CropHandle } from './photo-crop';
import type { Markers } from './photo-markers';
import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardCalibration, BoardCorners, ImagePoint } from '@/lib/board-vision/types';
import { Image } from 'expo-image';
import { useRef, useState } from 'react';
import { Platform, View } from 'react-native';
import Svg, { Circle, Line, Path, Polygon } from 'react-native-svg';
import { boardBarGuides, photoPointAtBrowserTap, photoPointAtTap } from '@/lib/board-vision/geometry';
import { translate } from '@/lib/i18n';
import { cropHandle, dragCrop, midpoint } from './photo-crop';
import { PhotoMarkers } from './photo-markers';
import { photoStyles } from './photo-styles';
import { fitPhoto, panPhoto } from './photo-zoom';
import { PositionAction } from './position-controls';

type Drag = { center: ImagePoint; start: ImagePoint; page: ImagePoint; corners: BoardCorners; handle: CropHandle };
const gold = '#FFC566';
const pad = 14;
// Keep a swipe on the crop surface from scrolling the browser underneath it.
const gestureStyle = Platform.OS === 'web' ? { padding: pad, touchAction: 'none' } : { padding: pad };
const sides = ['top', 'right', 'bottom', 'left'];

type PreviewProps = {
  photo: BoardPhoto;
  crop: BoardCalibration;
  drawing?: boolean;
  onChange?: (corners: BoardCorners) => void;
  onFinish?: () => void;
  busy?: boolean;
  markers?: Markers;
};

export function PhotoPreview({ photo, crop, drawing, onChange, onFinish, busy, markers }: PreviewProps) {
  const [layout, setLayout] = useState({ width: 0, height: 0 });
  const [focus, setFocus] = useState<ImagePoint>();
  const drag = useRef<Drag | null>(null);
  const { image, uri } = photo;
  const [target, setTarget] = useState(crop.corners);
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState<ImagePoint>();
  const fit = fitPhoto(layout, image, target);
  const scale = Math.max(fit.min, fit.scale * zoom);
  const center = pan ?? fit.center;
  const left = layout.width / 2 - center.x * scale - pad;
  const top = layout.height / 2 - center.y * scale - pad;
  const reset = (full: boolean) => {
    setTarget(crop.corners);
    setPan(full ? { x: image.width / 2, y: image.height / 2 } : undefined);
    setZoom(full ? 0 : 1);
  };
  const width = image.width * scale;
  const height = image.height * scale;
  const start = (event: GestureResponderEvent) => {
    const e = event.nativeEvent;
    let point;
    if (Platform.OS === 'web') {
      const bounds = (event.currentTarget as unknown as HTMLElement).getBoundingClientRect();
      const pointer = e.touches?.[0] ?? e;
      point = photoPointAtBrowserTap({ x: pointer.pageX, y: pointer.pageY }, {
        left: bounds.left + window.scrollX + pad,
        top: bounds.top + window.scrollY + pad,
        width,
        height,
      }, image);
    }
    else {
      point = photoPointAtTap({ x: e.locationX - pad, y: e.locationY - pad }, { width, height }, image);
    }
    // Allow a drag to begin in the gutter around an edge-to-edge screenshot.
    const origin = point ?? { x: (e.locationX - pad) / scale, y: (e.locationY - pad) / scale };
    const handle = !onChange ? { kind: 'pan' } as const : drawing ? { kind: 'draw' } as const : cropHandle(crop.corners, origin, scale);
    drag.current = { center, start: origin, page: { x: e.pageX, y: e.pageY }, corners: crop.corners, handle };
    if (handle.kind !== 'pan')
      setFocus(origin);
  };
  const move = (event: GestureResponderEvent) => {
    const d = drag.current;
    if (!d)
      return;
    const end = { x: d.start.x + (event.nativeEvent.pageX - d.page.x) / scale, y: d.start.y + (event.nativeEvent.pageY - d.page.y) / scale };
    if (d.handle.kind === 'pan') {
      setPan(panPhoto(d.center, { x: end.x - d.start.x, y: end.y - d.start.y }, image));
      return;
    }
    const next = dragCrop(d, end, image);
    if (next)
      onChange?.(next);
    const corners = next ?? crop.corners;
    setFocus(d.handle.kind === 'corner' ? corners[d.handle.index] : d.handle.kind === 'edge' ? midpoint(corners, d.handle.index) : end);
  };
  const stop = () => {
    if (drag.current?.corners !== crop.corners)
      onFinish?.();
    drag.current = null;
    setFocus(undefined);
  };
  return (
    <>
      <View style={[photoStyles.stage, { overflow: 'hidden' }, markers && { minHeight: 0 }]} onLayout={e => setLayout(e.nativeEvent.layout)}>
        {scale > 0 && (
          <View
            testID={onChange ? 'photo-preview' : 'photo-source'}
            accessibilityLabel={markers ? undefined : translate(drawing ? 'positions.photo.draw_hint' : 'positions.photo.mark_corners')}
            style={[gestureStyle, { position: 'absolute', left, top, width: width + pad * 2, height: height + pad * 2 }]}
            onStartShouldSetResponder={() => !busy}
            onResponderGrant={start}
            onResponderMove={move}
            onResponderRelease={stop}
            onResponderTerminate={stop}
            onResponderTerminationRequest={() => false}
          >
            <View style={{ width, height }} pointerEvents="none">
              <Image source={uri} style={{ position: 'absolute', width, height }} contentFit="fill" accessible={false} />
              {!!onChange && <Guides crop={crop} image={image} scale={scale} drawing={drawing} />}
            </View>
            {markers && <View pointerEvents="box-none" style={{ position: 'absolute', top: pad, left: pad, width, height }}><PhotoMarkers markers={markers} scale={scale} crop={crop} /></View>}
          </View>
        )}
        {focus && (
          <View pointerEvents="none" style={[photoStyles.lens, focus.x < image.width / 2 ? { right: 0 } : { left: 0 }]}>
            <Image source={uri} contentFit="fill" style={{ position: 'absolute', width: 2.5 * width, height: 2.5 * height, left: 48 - focus.x * scale * 2.5, top: 48 - focus.y * scale * 2.5 }} />
            <View style={{ width: 96, height: 1, backgroundColor: gold }} />
            <View style={{ position: 'absolute', height: 96, width: 1, backgroundColor: gold }} />
          </View>
        )}
      </View>
      <View style={photoStyles.tools}>
        <PositionAction iconOnly symbol="zoom-out" label={translate('positions.photo.zoom_out')} disabled={scale <= fit.min} testID="photo-minus" onPress={() => setZoom(Math.max(fit.min, scale / 1.5) / fit.scale)} />
        <PositionAction iconOnly symbol="zoom-in" label={translate('positions.photo.zoom_in')} disabled={scale >= fit.scale * 4} testID="photo-plus" onPress={() => setZoom(Math.min(4, scale * 1.5 / fit.scale))} />
        <PositionAction compact label={translate('positions.photo.board')} symbol="crosshair" onPress={() => reset(false)} testID="photo-fit" />
        <PositionAction compact label={translate('positions.photo.original')} symbol="maximize" onPress={() => reset(true)} testID="photo-full" />
      </View>
    </>
  );
}

function Guides({ crop, image, scale, drawing}: { crop: BoardCalibration; image: BoardPhoto['image']; scale: number; drawing?: boolean }) {
  const width = image.width * scale;
  const height = image.height * scale;
  const path = crop.corners.map(p => `${p.x},${p.y}`).join(' ');
  return (
    <View style={{ position: 'absolute', top: -pad, left: -pad }}>
      <Svg width={width + 2 * pad} height={height + 2 * pad} viewBox={`${-pad / scale} ${-pad / scale} ${image.width + 2 * pad / scale} ${image.height + 2 * pad / scale}`}>
        <Path d={`M0 0H${image.width}V${image.height}H0Z M${path}Z`} fillRule="evenodd" fill="#000" opacity={0.58} />
        <Polygon points={path} fill="none" stroke={gold} strokeWidth={2 / scale} />
        {boardBarGuides(crop.corners, crop.barRatio).map(([a, b]) => (
          <Line key={a.x} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={gold} strokeWidth={1.5 / scale} strokeDasharray={`${5 / scale},${4 / scale}`} />
        ))}
        {!drawing && crop.corners.map((p, i) => {
          const m = midpoint(crop.corners, i);
          const dx = i % 2 ? 0 : 10 / scale;
          const dy = i % 2 ? 10 / scale : 0;
          return (
            <Line key={sides[i]} x1={m.x - dx} x2={m.x + dx} y1={m.y - dy} y2={m.y + dy} stroke="white" strokeWidth={6 / scale} strokeLinecap="round" />
          );
        })}
        {!drawing && crop.corners.map((p, i) => <Circle key={sides[i]} cx={p.x} cy={p.y} r={9 / scale} fill={gold} stroke="white" strokeWidth={2 / scale} />)}
      </Svg>
    </View>
  );
}
