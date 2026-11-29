#!/usr/bin/env python3
"""Unit/integration tests for the multi-agent benchmark harness."""
import importlib.util,json,subprocess,sys,tempfile,unittest
from pathlib import Path
SCRIPT=Path(__file__).resolve().parents[2]/"tools"/"multi-agent-benchmark"/"benchmark.py"
SPEC=importlib.util.spec_from_file_location("benchmark",SCRIPT);benchmark=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(benchmark)
class HarnessTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.repo=self.root/"repo";self.repo.mkdir()
  subprocess.run(["git","init","-q",str(self.repo)],check=True);subprocess.run(["git","config","user.email","test@example.invalid"],cwd=self.repo,check=True);subprocess.run(["git","config","user.name","Benchmark Test"],cwd=self.repo,check=True)
  (self.repo/"README.md").write_text("fixture\n");subprocess.run(["git","add","README.md"],cwd=self.repo,check=True);subprocess.run(["git","commit","-qm","fixture"],cwd=self.repo,check=True)
  self.base=subprocess.check_output(["git","rev-parse","HEAD"],cwd=self.repo,text=True).strip();self.output=self.root/"output"
  self.adapter=self.root/"adapter.py";self.adapter.write_text("import json,os,pathlib\npathlib.Path('benchmark-output.txt').write_text('generated')\njson.dump({'provider':'test','model_id':'fake-1','runtime_version':'test','input_tokens':10,'output_tokens':20,'cost_usd':0.01,'acceptance_pass':True},open(os.environ['BENCHMARK_RESULT_FILE'],'w'))\n")
  self.verify=self.root/"verify.py";self.verify.write_text("from pathlib import Path\nassert Path('benchmark-output.txt').read_text()=='generated'\n")
  self.plan={"schema_version":1,"benchmark_id":"test","repetitions":1,"randomize_order":False,"tasks":[{"task_id":"task-1","prompt":"Create marker","acceptance_criteria":["File exists"],"verification":[{"name":"marker","argv":[sys.executable,str(self.verify)]}]}],"configurations":[{"config_id":"A","argv":[sys.executable,str(self.adapter)],"timeout_seconds":20},{"config_id":"B","argv":[sys.executable,str(self.adapter)],"timeout_seconds":20}]}
 def tearDown(self):self.tmp.cleanup()
 def test_valid_plan(self):self.assertEqual(benchmark.validate_plan(self.plan),[])
 def test_rejects_shell_command_string(self):
  p=json.loads(json.dumps(self.plan));p["configurations"][0]["argv"]="python agent.py";self.assertTrue(any("argv" in e for e in benchmark.validate_plan(p)))
 def test_rejects_duplicate_ids(self):
  p=json.loads(json.dumps(self.plan));p["configurations"][1]["config_id"]="A";self.assertTrue(any("unique" in e for e in benchmark.validate_plan(p)))
 def test_runs_fresh_worktrees_and_records_artifacts(self):
  rows=benchmark.run_matrix(self.repo,self.plan,self.output,self.base);self.assertEqual(len(rows),2)
  records=benchmark.load_jsonl(self.output/"runs.jsonl");self.assertEqual(len(records),2);self.assertTrue(all(x["verification_pass"] for x in records));self.assertTrue(all(x["acceptance_pass"] for x in records))
  self.assertTrue(all((Path(x["artifact_uri"])/"result.patch").is_file() for x in records));self.assertFalse((self.repo/"benchmark-output.txt").exists())
  md,cs=benchmark.make_report(self.output);self.assertTrue(md.is_file());self.assertTrue(cs.is_file());self.assertIn("Recorded benchmark runs",md.read_text())
 def test_dry_run_does_not_launch_adapters(self):
  benchmark.run_matrix(self.repo,self.plan,self.output,self.base,dry=True);self.assertFalse((self.output/"runs.jsonl").exists())
 def test_human_evaluation_is_separate(self):
  rows=benchmark.run_matrix(self.repo,self.plan,self.output,self.base);args=type("Args",(),{"output_dir":str(self.output),"run_id":rows[0]["run_id"],"failure_class":"human/process","acceptance_pass":"false","human_interventions":2,"rework_count":1,"integration_failures":0,"defect_count":1,"notes":"Reviewer found defect."})()
  benchmark.evaluate(args);md,_=benchmark.make_report(self.output);self.assertIn("1 / 2",md.read_text())
 def test_rejects_unknown_adapter_fields(self):
  path=self.root/"result.json";path.write_text(json.dumps({"api_key":"not-allowed"}))
  with self.assertRaises(benchmark.BenchmarkError):benchmark.read_adapter_result(path)
if __name__=="__main__":unittest.main()
