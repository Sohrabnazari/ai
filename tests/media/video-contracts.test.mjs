#!/usr/bin/env node
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const load = async (file) => JSON.parse(await readFile(file, "utf8"));
const taxonomy = await load("packs/video-editing/video-editing-taxonomy.json");
const requestSchema = await load("packs/video-editing/video-edit-request.schema.json");
const request = await load("packs/video-editing/video-edit-request.example.json");
const edlSchema = await load("packs/video-editing/video-edit-list.schema.json");
const edlExample = await load("packs/video-editing/video-edit-list.example.json");
const profileSchema = await load("packs/video-editing/video-edit-profile.schema.json");
const profile = await load("packs/video-editing/video-edit-profile.example.json");
const manifest = await load("packs/video-editing/manifest.json");
const registry = await load("registry/skills.json");

const categories = taxonomy.classification_axes.content_categories;
const styles = taxonomy.classification_axes.editing_styles;
const formats = taxonomy.classification_axes.delivery_formats;
const unique = (values) => assert.equal(new Set(values).size, values.length, "duplicate taxonomy IDs");
unique(categories.map((item) => item.id));
unique(styles.map((item) => item.id));
unique(formats.map((item) => item.id));

const categoryIds = new Set(categories.map((item) => item.id));
const styleIds = new Set(styles.map((item) => item.id));
for (const style of styles) {
  assert.ok(style.compatible_content.length > 0, style.id + " has no compatible content category");
  for (const id of style.compatible_content) assert.ok(categoryIds.has(id), style.id + " references unknown category " + id);
}
assert.ok(categoryIds.has(request.content.primary), "request example primary category is not registered");
for (const id of request.content.secondary) assert.ok(categoryIds.has(id), "unknown secondary category " + id);
for (const id of request.editing.style_profiles) assert.ok(styleIds.has(id), "unknown editing style " + id);
assert.ok(request.content.classification_confidence >= 0 && request.content.classification_confidence <= 1);
assert.equal(requestSchema.properties.content.required.includes("primary"), true);
assert.equal(edlSchema.properties.segments.items.properties.transition.enum.includes("cut"), true);
assert.ok(edlExample.segments.length > 0);
for (const segment of edlExample.segments) {
  assert.ok(segment.end_seconds > segment.start_seconds);
  assert.ok(segment.speed >= 0.5 && segment.speed <= 2);
  if (segment.effects?.zoom) assert.ok(segment.effects.zoom.factor >= 1 && segment.effects.zoom.factor <= 1.5);
  if (segment.effects?.shake) assert.ok(segment.effects.shake.amplitude_px <= 20 && segment.effects.shake.frequency_hz <= 30);
  if (segment.effects?.flash) assert.ok(segment.effects.flash.opacity >= 0 && segment.effects.flash.opacity <= 1);
}
assert.equal(profile.schema_version, "1.0.0");
assert.equal(profileSchema.properties.schema_version.const, profile.schema_version);

const requiredPackFiles = [
  "video-editing-taxonomy.json",
  "video-editing-category-playbooks.md",
  "video-edit-request.schema.json",
  "video-edit-request.example.json",
  "video-edit-list.schema.json",
  "implementation-roadmap.md",
  "runtime/README.md",
  "runtime/video-workbench.mjs"
];
const registered = new Set(manifest.files.map((file) => file.source));
for (const file of requiredPackFiles) assert.ok(registered.has(file), "manifest missing " + file);
assert.ok(manifest.dependencies.skills.includes("video-edit-classifier"));
assert.equal(registry["video-edit-classifier"], "skills/video-edit-classifier");

console.log(JSON.stringify({
  status: "passed",
  categories: categories.length,
  styles: styles.length,
  deliveryFormats: formats.length,
  validated: ["taxonomy IDs and references", "categorized request example", "edit profile schema/example", "EDL schema/example and bounded effects", "pack manifest assets and dependencies", "skill registry"]
}, null, 2));
