"""Tests for diff parser."""
from mimo_review.diff_parser import parse_diff, detect_language


def test_detect_language():
    assert detect_language("main.py") == "python"
    assert detect_language("app.ts") == "typescript"
    assert detect_language("lib.rs") == "rust"
    assert detect_language("unknown.xyz") == "unknown"


def test_parse_simple_diff():
    diff = """diff --git a/main.py b/main.py
index abc123..def456 100644
--- a/main.py
+++ b/main.py
@@ -1,3 +1,4 @@
 import os
+import sys
 
 def main():
+    print("hello")
-    pass
"""
    files = parse_diff(diff)
    assert len(files) == 1
    assert files[0].path == "main.py"
    assert files[0].additions == 3
    assert files[0].deletions == 1
    assert files[0].language == "python"


def test_parse_multiple_files():
    diff = """diff --git a/a.py b/a.py
new file mode 100644
--- /dev/null
+++ b/a.py
@@ -0,0 +1,3 @@
+def hello():
+    pass
+
diff --git b/b.js b/b.js
--- a/b.js
+++ b/b.js
@@ -1,5 +1,6 @@
 function test() {
+  console.log("hi");
   return true;
 }
 
 module.exports = test;
"""
    files = parse_diff(diff)
    assert len(files) == 2
