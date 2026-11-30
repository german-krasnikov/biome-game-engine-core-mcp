// Project-specific projection of the validated TOOL surface, shared by both native generators.
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [toolchain, source] = process.argv.slice(2);
const host = resolve(toolchain, 'implementations/typescript/packages/biome/src/support/render-surface.mjs');
const { readSurfaceSource } = await import(pathToFileURL(host));
const uses = readSurfaceSource(source, { dir: import.meta.dirname, constructDirs: ['constructs'] });
const fields = bindings => Object.fromEntries([...bindings].map(([key, value]) => [key, value.raw]));
const tools = uses.map(use => {
    const rows = kind => use.items.flatMap((item, i) => use.itemKinds[i] === kind ? [fields(item)] : []);
    const once = (kind, key) => rows(kind)[0]?.[key] ?? null;
    const level = once('LEVEL', 'level');
    const blast = once('BLAST', 'blast');
    return {
        ...fields(use.head),
        forward: rows('FORWARD').length > 0,
        handler: once('HANDLER', 'class'), module: once('MODULE', 'module'),
        func: once('FUNC', 'func'), cmd: once('CMD', 'cmd'),
        level: level === null || level === 'ALWAYS' ? level : Number(level),
        blast: blast === null ? null : Number(blast), expect: once('EXPECT', 'token'),
        tags: rows('TAG').map(row => row.tag),
        reads: rows('READ').flatMap(Object.values), actions: rows('ACTION').flatMap(Object.values),
        args: rows('ARG').map(row => ({
            name: row.aname, type: row.atype, internal_name: row.iname ?? null,
            description: row.adesc, required: row.default === undefined, default: row.default,
        })),
    };
});
process.stdout.write(JSON.stringify(tools));
