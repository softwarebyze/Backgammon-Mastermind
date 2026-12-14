import type { BoardPhoto } from './load-photo';

/** Use the browser's oriented pixels directly so screenshot edges survive import. */
export async function decodePhoto(uri: string): Promise<BoardPhoto> {
  const photo = new Image();
  await new Promise<void>((resolve, reject) => {
    photo.onload = () => resolve();
    photo.onerror = () => reject(new Error('Could not decode photo'));
    photo.src = uri;
  });
  const canvas = document.createElement('canvas');
  const scale = Math.min(1, 1000 / Math.max(photo.naturalWidth, photo.naturalHeight));
  canvas.width = Math.max(1, Math.round(photo.naturalWidth * scale));
  canvas.height = Math.max(1, Math.round(photo.naturalHeight * scale));
  try {
    const ctx = canvas.getContext('2d');
    if (!ctx)
      throw new Error('Could not read photo pixels');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(photo, 0, 0, canvas.width, canvas.height);
    const image = ctx.getImageData(0, 0, canvas.width, canvas.height);
    try {
      return { uri, image, capturedAt: Date.now(), jpeg: canvas.toDataURL('image/jpeg', 0.9) };
    }
    catch { return { uri, image }; }
  }
  finally {
    canvas.width = canvas.height = 0;
  }
}
