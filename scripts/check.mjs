#!/usr/bin/env node
// Checks the marketplace: names, versions, marketplace entries and skill frontmatter.
// It has no dependencies. The CI runs it before each release.
// Usage: node scripts/check.mjs
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const errors = [];
const fail = (message) => errors.push(message);

function readJson(path) {
  try {
    return JSON.parse(readFileSync(path, 'utf8'));
  } catch (error) {
    fail(`${path}: ${error.message}`);
    return null;
  }
}

function subdirs(path) {
  if (!existsSync(path)) return [];
  return readdirSync(path).filter((name) => statSync(join(path, name)).isDirectory());
}

// Reads one field of the YAML frontmatter: a plain, quoted or block scalar.
function frontmatterField(frontmatter, key) {
  const lines = frontmatter.split('\n');
  const index = lines.findIndex((line) => line.startsWith(`${key}:`));
  if (index < 0) return undefined;
  let value = lines[index].slice(key.length + 1).trim();
  if (/^[|>][+-]?$/.test(value)) {
    const block = [];
    for (const line of lines.slice(index + 1)) {
      if (!/^\s/.test(line)) break;
      block.push(line.trim());
    }
    return block.join(' ');
  }
  if (/^(["']).*\1$/.test(value)) value = value.slice(1, -1);
  return value;
}

const claudeMarket = readJson('.claude-plugin/marketplace.json');
const codexMarket = readJson('.agents/plugins/marketplace.json');
const releaseConfig = readJson('release-please-config.json');
const releaseManifest = readJson('.release-please-manifest.json');

if (claudeMarket && codexMarket && claudeMarket.name !== codexMarket.name) {
  fail(`marketplace name: Claude Code "${claudeMarket.name}", Codex "${codexMarket.name}"`);
}

const plugins = subdirs('plugins');
for (const plugin of plugins) {
  const root = `plugins/${plugin}`;
  const claude = readJson(`${root}/.claude-plugin/plugin.json`);
  const codex = readJson(`${root}/.codex-plugin/plugin.json`);
  if (!claude || !codex) continue;

  for (const [tool, manifest] of [['Claude Code', claude], ['Codex', codex]]) {
    if (manifest.name !== plugin) fail(`${root}: the ${tool} manifest has the name "${manifest.name}"`);
  }
  const version = claude.version;
  if (!/^\d+\.\d+\.\d+$/.test(version ?? '')) fail(`${root}: "${version}" is not a version x.y.z`);
  if (codex.version !== version) fail(`${root}: Claude Code version ${version}, Codex version ${codex.version}`);
  const versionTxt = existsSync(`${root}/version.txt`) ? readFileSync(`${root}/version.txt`, 'utf8').trim() : undefined;
  if (versionTxt !== version) fail(`${root}/version.txt: "${versionTxt}", plugin.json: "${version}"`);
  if (releaseManifest?.[root] !== version) {
    fail(`.release-please-manifest.json: "${root}" is "${releaseManifest?.[root]}", plugin.json is "${version}"`);
  }
  if (!releaseConfig?.packages?.[root]) fail(`release-please-config.json: no package "${root}"`);

  const claudeEntry = claudeMarket?.plugins?.find((entry) => entry.name === plugin);
  if (!claudeEntry) fail(`.claude-plugin/marketplace.json: no entry "${plugin}"`);
  else {
    if (claudeEntry.source !== `./${root}`) fail(`.claude-plugin/marketplace.json: "${plugin}" has the source "${claudeEntry.source}"`);
    if ('version' in claudeEntry) fail(`.claude-plugin/marketplace.json: remove "version" from "${plugin}"; plugin.json holds it`);
  }
  const codexEntry = codexMarket?.plugins?.find((entry) => entry.name === plugin);
  if (!codexEntry) fail(`.agents/plugins/marketplace.json: no entry "${plugin}"`);
  else if (codexEntry.source?.path !== `./${root}`) {
    fail(`.agents/plugins/marketplace.json: "${plugin}" has the path "${codexEntry.source?.path}"`);
  }

  const skills = subdirs(`${root}/skills`);
  if (skills.length === 0) fail(`${root}: no skill in skills/`);
  for (const skill of skills) {
    const path = `${root}/skills/${skill}/SKILL.md`;
    if (!existsSync(path)) {
      fail(`${path}: the file is missing`);
      continue;
    }
    const match = readFileSync(path, 'utf8').match(/^---\n([\s\S]*?)\n---\n/);
    if (!match) {
      fail(`${path}: no frontmatter`);
      continue;
    }
    const name = frontmatterField(match[1], 'name');
    const description = frontmatterField(match[1], 'description');
    if (name !== skill) fail(`${path}: the name "${name}" is not the directory name`);
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(name ?? '') || name.length > 64) {
      fail(`${path}: the name must have 1 to 64 characters: a-z, 0-9 and "-"`);
    }
    if (!description) fail(`${path}: no description`);
    else {
      if (description.length > 1024) fail(`${path}: the description has ${description.length} characters, the limit is 1024`);
      if (/[<>]/.test(description)) fail(`${path}: the description must not contain "<" or ">"`);
    }
  }
}

for (const entry of claudeMarket?.plugins ?? []) {
  if (!plugins.includes(entry.name)) fail(`.claude-plugin/marketplace.json: "${entry.name}" has no directory in plugins/`);
}
for (const entry of codexMarket?.plugins ?? []) {
  if (!plugins.includes(entry.name)) fail(`.agents/plugins/marketplace.json: "${entry.name}" has no directory in plugins/`);
}

if (errors.length > 0) {
  for (const error of errors) console.error(`ERROR ${error}`);
  process.exit(1);
}
console.log(`OK: ${plugins.length} plugin(s): ${plugins.join(', ')}`);
