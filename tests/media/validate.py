#!/usr/bin/env python3
"""Validate media production schemas and fixtures using a supported JSON Schema subset."""
import json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PACK=ROOT/"packs/media-production"
FIXTURES=ROOT/"tests/media/fixtures"
def fail(msg): raise SystemExit("media contract validation failed: "+msg)
def load(path):
 try: return json.loads(path.read_text(encoding="utf-8"))
 except Exception as exc: fail(f"{path}: {exc}")
def validate(value,schema,path="$"):
 typ=schema.get("type")
 if typ=="object":
  if not isinstance(value,dict): fail(path+": expected object")
  for key in schema.get("required",[]):
   if key not in value: fail(path+": missing "+key)
  props=schema.get("properties",{})
  if schema.get("additionalProperties") is False and set(value)-set(props): fail(path+": unexpected keys")
  for key,item in value.items():
   if key in props: validate(item,props[key],path+"."+key)
   elif isinstance(schema.get("additionalProperties"),dict): validate(item,schema["additionalProperties"],path+"."+key)
 elif typ=="array":
  if not isinstance(value,list) or len(value)<schema.get("minItems",0): fail(path+": invalid array")
  for i,item in enumerate(value): validate(item,schema.get("items",{}),f"{path}[{i}]")
 elif typ=="string":
  if not isinstance(value,str) or len(value)<schema.get("minLength",0): fail(path+": invalid string")
  if "pattern" in schema and not re.fullmatch(schema["pattern"],value): fail(path+": pattern mismatch")
 elif typ=="integer":
  if not isinstance(value,int) or isinstance(value,bool): fail(path+": expected integer")
 elif typ=="number":
  if not isinstance(value,(int,float)) or isinstance(value,bool): fail(path+": expected number")
 elif typ=="boolean" and not isinstance(value,bool): fail(path+": expected boolean")
 if "const" in schema and value!=schema["const"]: fail(path+": const mismatch")
 if "enum" in schema and value not in schema["enum"]: fail(path+": enum mismatch")
 if isinstance(value,(int,float)) and not isinstance(value,bool):
  if value<schema.get("minimum",value) or value>schema.get("maximum",value): fail(path+": numeric bound")
def main():
 for schema_name,fixture_name in [("production-brief.schema.json","production-brief.json"),("run-evidence.schema.json","run-evidence.json"),("studio-profile.schema.json","studio-profile.json"),("studio-storyboard.schema.json","studio-storyboard.json"),("studio-storyboard.schema.json","video-studio-render-smoke.json"),("asset-catalogue.schema.json","asset-catalogue.json"),("caption-track.schema.json","caption-track.json")]:
  schema=load(PACK/"schemas"/schema_name); fixture=load(FIXTURES/fixture_name)
  if schema.get("$schema")!="https://json-schema.org/draft/2020-12/schema": fail(schema_name+": wrong draft")
  validate(fixture,schema)
 profile=load(FIXTURES/"studio-profile.json")
 storyboard=load(FIXTURES/"studio-storyboard.json")
 smoke_storyboard=load(FIXTURES/"video-studio-render-smoke.json")
 manifest=load(PACK/"manifest.json")
 if profile["language"]!="en-US": fail("starter studio profile must default to English (en-US)")
 if not any(item.get("source")=="tools/video-studio-renderer.mjs" for item in manifest.get("files",[])): fail("renderer must be registered in the media-production pack manifest")
 if not any(item.get("source")=="tools/media_asset_catalogue.py" for item in manifest.get("files",[])): fail("asset catalogue validator must be registered in the media-production pack manifest")
 if not any(item.get("source")=="tools/video-studio-captions.mjs" for item in manifest.get("files",[])): fail("caption compiler must be registered in the media-production pack manifest")
 if not any(item.get("source")=="studio-ui/index.html" for item in manifest.get("files",[])): fail("Video Studio UI must be registered in the media-production pack manifest")
 if not any(item.get("source")=="studio-ui/README.md" for item in manifest.get("files",[])): fail("Video Studio UI guide must be registered in the media-production pack manifest")
 if not profile.get("content_brief",{}).get("topic"): fail("studio profile fixture must include a topic")
 if profile.get("content_brief",{}).get("script_mode")=="provided" and not profile.get("content_brief",{}).get("script_text"): fail("provided-script profile fixture must include script text")
 if "production_options" not in profile: fail("studio profile fixture must include selectable production options")
 if any(scene["asset_ids"] for scene in smoke_storyboard["scenes"]): fail("renderer smoke fixture must use offline procedural scenes")
 if len(smoke_storyboard["scenes"]) != 3: fail("renderer smoke fixture must contain three scenes")
 if sum(1 for scene in smoke_storyboard["scenes"] if scene["transition_out"] in {"fade","dissolve"}) != 2: fail("renderer smoke fixture must exercise two transitions")
 if sum(len(scene["animation"]) for scene in smoke_storyboard["scenes"]) != 2: fail("renderer smoke fixture must exercise two title animations")
 if any(animation["target"] != "title" or animation["action"] not in {"fade","move"} for scene in smoke_storyboard["scenes"] for animation in scene["animation"]): fail("renderer smoke fixture uses an unsupported animation")
 caption_track=load(FIXTURES/"caption-track.json")
 if caption_track["language"]!="en-US": fail("caption fixture must default to English (en-US)")
 if profile["style"] not in {"isometric","diorama","clay","paper","flat"}: fail("unsupported studio style")
 if profile["asset_policy"]["unknown_rights_block"] is not True: fail("unknown asset rights must block")
 if profile["approval"]["human_approval_required"] is not True: fail("human approval must remain required")
 if any(k.lower() in {"api_key","token","password","secret","authorization"} for k in profile): fail("profile must not contain credentials")
 previous_end=-1
 seen=set()
 for scene in storyboard["scenes"]:
  if scene["id"] in seen: fail("duplicate scene id")
  seen.add(scene["id"])
  if scene["end_frame"] <= scene["start_frame"]: fail("scene end must be after start")
  if scene["start_frame"] < previous_end: fail("scene frame ranges overlap or are out of order")
  previous_end=scene["end_frame"]
  for animation in scene["animation"]:
   if animation["end_frame"] <= animation["start_frame"]: fail("animation end must be after start")
   if animation["start_frame"] < scene["start_frame"] or animation["end_frame"] > scene["end_frame"]: fail("animation must stay inside its scene")
 print("Validated 7 media schema/fixture pairs, including Video Studio profile/storyboard and selectable production options.")
if __name__=="__main__": main()
