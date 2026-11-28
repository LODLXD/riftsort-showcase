// Reads the current version and its notes for the release workflow.
//
// The source of truth is the package.json and pyproject.toml files (they must
// all carry the same version) and the app's hand-written changelog. The script
// stops if anything does not match, so there is never a half-made release.
//
// Inputs via environment variables:
//   PACKAGES   paths to package.json or pyproject.toml, separated by spaces
//   CHANGELOG  path to the changelog file (.js or .ts) that exports CHANGELOG
// Outputs:
//   version=<x.y.z> in $GITHUB_OUTPUT, the notes in release-notes.md

import { appendFileSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

// GitHub Actions reads log lines starting with "::" as commands
// (::add-mask::, ::warning:: …). Therefore:
// 1. Content from the changelog only goes to release-notes.md, never to the log.
// 2. Error messages are escaped as GitHub specifies, so a line break in a
//    value cannot create a command line of its own.
function escapeCommandData(text) {
  return String(text).replaceAll('%', '%25').replaceAll('\r', '%0D').replaceAll('\n', '%0A');
}

function fail(message) {
  console.error(`::error::${escapeCommandData(message)}`);
  process.exit(1);
}

const packages = (process.env.PACKAGES ?? '').split(/\s+/).filter(Boolean);
if (packages.length === 0) fail('PACKAGES is empty.');

// pyproject.toml: only read the line version = "x.y.z" in the [project] section.
// A full TOML parser would be an extra dependency for a single line.
function versionFromToml(text) {
  const project = text.split(/^\[/m).find((part) => part.startsWith('project]'));
  return project?.match(/^version\s*=\s*"([^"]*)"/m)?.[1];
}

const versions = packages.map((path) => {
  const text = readFileSync(path, 'utf8');
  return { path, version: path.endsWith('.toml') ? versionFromToml(text) : JSON.parse(text).version };
});
const version = versions[0].version;
const mismatched = versions.filter((v) => v.version !== version);
if (mismatched.length > 0) {
  fail(`Versions do not match: ${versions.map((v) => `${v.path}=${v.version}`).join(', ')}`);
}
// Plain SemVer only, so nothing unexpected ends up in tag names or commands.
if (!/^\d+\.\d+\.\d+$/.test(version)) fail(`Invalid version: ${version}`);

const changelogPath = process.env.CHANGELOG;
if (!changelogPath) fail('CHANGELOG is not set.');
// Node 24 loads .ts files directly (types are stripped), .js as an ES module.
const { CHANGELOG } = await import(pathToFileURL(resolve(changelogPath)).href);
const entry = CHANGELOG?.find((e) => e.version === version);
if (!entry) fail(`The changelog (${changelogPath}) has no entry for ${version}.`);

const items = entry.notes ?? entry.changes ?? [];
if (items.length === 0) fail(`The changelog entry for ${version} has no items.`);

// The notes are user-facing like the in-app changelog, so they stay German
const date = entry.date ? new Date(`${entry.date}T12:00:00Z`).toLocaleDateString('de-DE') : null;
const notes = [
  date ? `Veröffentlicht am ${date}.` : null,
  '',
  '## Was ist neu',
  '',
  // An item stays one list item, even if it contains line breaks.
  ...items.map((p) => `- ${String(p).replace(/\s*\r?\n\s*/g, ' ')}`),
  '',
]
  .filter((line) => line !== null)
  .join('\n');

writeFileSync('release-notes.md', notes);
if (process.env.GITHUB_OUTPUT) appendFileSync(process.env.GITHUB_OUTPUT, `version=${version}\n`);
// Only checked values go to the log: the version (plain SemVer) and a number.
console.log(`Version ${version}, ${items.length} items from the changelog, notes in release-notes.md`);
