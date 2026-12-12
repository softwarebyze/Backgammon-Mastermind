import demo from '../../../assets/board-vision/demo-web.json';

// Include the example in the page bundle, even before the first offline tap.
export const demoUri = () => Promise.resolve(demo.uri);
