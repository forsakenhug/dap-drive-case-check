import json
import subprocess
import sys
import unittest
from pathlib import Path
from check_trace import compare

def sample(*paths):
    return {"command":"stackTrace","success":True,"body":{"stackFrames":[
        {"id": i+10, "line":i+1, "source":{"path": path}}
        for i,path in enumerate(paths)]}}

class TraceTest(unittest.TestCase):
    def test_mixed_frames(self):
        found=compare(r"C:\work\app.js",sample(r"c:\work\app.js",r"C:\work\app.js",r"D:\work\app.js",None))
        self.assertEqual([f["match"] for f in found],["drive-case-only","exact","different","missing-path"])
        self.assertEqual(found[0]["id"],10)
        self.assertEqual(found[0]["line"],1)

    def test_preserves_case_outside_drive(self):
        self.assertEqual(compare(r"C:\Work\app.js",sample(r"c:\work\app.js"))[0]["match"],"different")

    def test_does_not_merge_drive_relative(self):
        self.assertEqual(compare(r"C:work\app.js",sample(r"c:work\app.js"))[0]["match"],"different")

    def test_does_not_merge_unc_or_uri(self):
        for a,b in [(r"\\Host\Share\app.js",r"\\host\Share\app.js"),("file:///C:/app.js","file:///c:/app.js")]:
            self.assertEqual(compare(a,sample(b))[0]["match"],"different")

    def test_case_check_with_forward_slash(self):
        self.assertEqual(compare("C:/src/app.js",sample("c:/src/app.js"))[0]["match"],"drive-case-only")

    def test_bad_response(self):
        with self.assertRaises(ValueError):
            compare("C:/app.js",{"command":"threads","success": True})

    def test_cli_raw_response_and_statuses(self):
        cli=Path(__file__).with_name("check_trace.py")
        for data,code in [(sample("c:/app.js"),1),(sample("C:/app.js"),0),({"command":"stackTrace"},2)]:
            result=subprocess.run([sys.executable,str(cli),"C:/app.js","-"],input=json.dumps(data),capture_output=True,text=True)
            self.assertEqual(result.returncode,code)
            if code != 2:
                self.assertNotIn("C:/app.js",result.stdout)

if __name__ == "__main__":
    unittest.main()
