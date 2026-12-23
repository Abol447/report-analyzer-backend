import { readdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';

async function collect(directory) {
  const entries = await readdir(directory, { withFileTypes: true });
  const groups = await Promise.all(entries.map((entry) => entry.isDirectory()
    ? collect(join(directory, entry.name)) : [join(directory, entry.name)]));
  return groups.flat();
}
const files = (await collect('src')).filter((path) => path.endsWith('.jsx'));
const failures = [];
for (const file of files) {
  const lines = (await readFile(file, 'utf8')).trimEnd().split(/\r?\n/).length;
  if (lines > 100) failures.push(`${file}: ${lines} lines`);
}
if (failures.length) { console.error(failures.join('\n')); process.exitCode = 1; }
else console.log(`All ${files.length} JSX files are at most 100 lines.`);
