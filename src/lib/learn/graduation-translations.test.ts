import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const dir = join(__dirname, '../../translations');
const read = (file: string) => JSON.parse(readFileSync(join(dir, file), 'utf8')).learn.graduation as Record<string, string>;
const english = read('en.json');
const keys = ['title', 'quiz_title', 'quiz_wrong', 'play_cta'];

it.each(readdirSync(dir).filter(file => file.endsWith('.json') && file !== 'en.json'))('translates the graduation controls and certificate in %s', (file) => {
  const graduation = read(file);
  for (const key of keys) {
    // A missing or blank string must fail too, not just an English copy.
    expect({ key, text: graduation[key] }).toEqual({ key, text: expect.stringMatching(/\S/) });
    expect({ key, text: graduation[key] }).not.toEqual({ key, text: english[key] });
  }
});
