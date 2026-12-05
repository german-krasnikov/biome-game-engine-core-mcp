import { execFileSync } from 'node:child_process';
import { appendFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const cli = process.env.BIOME_CLI;
const node = process.env.BIOME_NODE;
const { readSurface, surfaceDefs } = await import(pathToFileURL(cli).href + '?lib');
const dirs = [join(import.meta.dirname, 'constructs')];

for (const name of ['tool', 'const', 'contracts']) {
    execFileSync(node, [cli, 'verify', '--construct-examples', join(dirs[0], name + '.examples')], { stdio: 'inherit' });
}

const source = join(import.meta.dirname, 'contracts.biome');
const { uses, diagnostics } = readSurface('contracts', readFileSync(source, 'utf8'), source, { dirs });
if (diagnostics.length) {
    for (const { file, line, col, code, message } of diagnostics) {
        console.error(`${file}:${line}:${col}: ${code}: ${message}`);
    }
    process.exit(1);
}

const constants = Object.fromEntries(uses.map(({ head }) => [head.get('name').raw, head.get('value').raw]));
execFileSync('python3', [join(import.meta.dirname, 'check_contract_runtime.py')], {
    input: JSON.stringify(constants),
    stdio: ['pipe', 'inherit', 'inherit'],
});

if (process.env.BIOME_CHECK_TRACE) {
    const toolDefinition = surfaceDefs('tools', dirs).path;
    appendFileSync(process.env.BIOME_CHECK_TRACE, `${source}\n${toolDefinition}\n`);
}
