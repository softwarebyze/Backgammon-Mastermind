import type { PhotoEntry } from './photo-history';
import { useState } from 'react';
import { Image, Pressable, ScrollView, View } from 'react-native';
import { Text } from '@/components/ui/text';
import { translate } from '@/lib/i18n';
import { deletePhoto, historyEntries, historyKeys } from './photo-history';
import { photoStyles } from './photo-styles';
import { fitPhoto } from './photo-zoom';
import { PositionAction } from './position-controls';
import { styles } from './position-styles';

function hasHistory() {
  try {
    return historyKeys().length > 0;
  }
  catch { return false; }
}

function Thumbnail({ item }: { item: PhotoEntry }) {
  const { scale, center } = fitPhoto({ width: 194, height: 140 }, item, item.crop.corners);
  return (
    <View style={{ width: 166, height: 112, borderRadius: 10, overflow: 'hidden', backgroundColor: '#000' }}>
      <Image source={{ uri: item.jpeg }} style={{ position: 'absolute', width: item.width * scale, height: item.height * scale, left: 83 - center.x * scale, top: 56 - center.y * scale }} />
    </View>
  );
}

export function PhotoHistoryList({ busy, reopen }: { busy: boolean; reopen: (saved: PhotoEntry) => void }) {
  const [available, setAvailable] = useState(hasHistory);
  const [entries, setEntries] = useState<PhotoEntry[]>([]);
  const [pending, setPending] = useState<number>();
  const [failed, setFailed] = useState(false);
  if (!available)
    return null;
  const update = (remove?: number) => {
    try {
      if (remove)
        deletePhoto(remove);
      const next = historyEntries();
      setAvailable(next.length > 0);
      setEntries(next);
      setPending(undefined);
      setFailed(false);
    }
    catch { setFailed(true); }
  };
  return (
    <>
      <PositionAction
        compact
        testID="photo-history"
        symbol="clock"
        label={translate('positions.photo.history')}
        selected={!!entries.length}
        disabled={busy}
        onPress={() => entries.length ? setEntries([]) : update()}
      />
      {failed && <Text style={styles.error}>{translate('positions.photo.history_error')}</Text>}
      {!!entries.length && (
        <>
          <Text style={[styles.caption, photoStyles.label]}>{translate('positions.photo.history_note')}</Text>
          <ScrollView horizontal contentContainerStyle={{ gap: 12, paddingBottom: 6 }}>
            {entries.map((item, index) => {
              const date = new Date(item.id).toLocaleString();
              return (
                <View key={item.id} style={{ width: 166, gap: 4 }}>
                  <Pressable accessibilityRole="button" accessibilityLabel={date} disabled={busy} testID={`photo-reopen-${index}`} onPress={() => reopen(item)}>
                    <Thumbnail item={item} />
                    <Text style={[styles.caption, photoStyles.label]}>{date}</Text>
                  </Pressable>
                  <View style={photoStyles.row}>
                    <PositionAction compact iconOnly={pending !== item.id} testID={`photo-delete-${index}`} label={translate('positions.delete')} symbol="trash-2" disabled={busy} onPress={() => pending === item.id ? update(item.id) : setPending(item.id)} />
                    {pending === item.id && <PositionAction compact iconOnly label={translate('home.confirm_cancel')} symbol="x" onPress={() => setPending(undefined)} />}
                  </View>
                </View>
              );
            })}
          </ScrollView>
        </>
      )}
    </>
  );
}
