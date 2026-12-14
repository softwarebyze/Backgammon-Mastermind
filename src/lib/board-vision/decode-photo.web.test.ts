import { decodePhoto } from './decode-photo.web';

it('reads a resized browser image directly and releases the canvas', async () => {
  const pixels = { width: 400, height: 1000, data: new Uint8ClampedArray(4) };
  const ctx = { fillRect: jest.fn(), drawImage: jest.fn(), getImageData: jest.fn(() => pixels) };
  const canvas = { toDataURL: () => 'data:image/jpeg;base64,AQID', width: 0, height: 0, getContext: () => ctx };
  const image = {
    naturalWidth: 1200,
    naturalHeight: 3000,
    onload: () => {},
    uri: '',
    get src() { return this.uri; },
    set src(uri: string) {
      this.uri = uri;
      this.onload();
    },
  };
  const previousImage = Object.getOwnPropertyDescriptor(globalThis, 'Image');
  const previousDocument = Object.getOwnPropertyDescriptor(globalThis, 'document');
  Object.defineProperty(globalThis, 'Image', { configurable: true, value: jest.fn(() => image) });
  Object.defineProperty(globalThis, 'document', { configurable: true, value: { createElement: () => canvas } });
  try {
    await expect(decodePhoto('blob:local')).resolves.toEqual({ uri: 'blob:local', capturedAt: expect.any(Number), jpeg: 'data:image/jpeg;base64,AQID', image: pixels });
    expect(ctx.drawImage).toHaveBeenCalledWith(image, 0, 0, 400, 1000);
    expect(canvas.width).toBe(0);
  }
  finally {
    if (previousImage)
      Object.defineProperty(globalThis, 'Image', previousImage);
    else Reflect.deleteProperty(globalThis, 'Image');
    if (previousDocument)
      Object.defineProperty(globalThis, 'document', previousDocument);
    else Reflect.deleteProperty(globalThis, 'document');
  }
});
