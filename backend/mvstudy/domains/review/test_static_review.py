import contextlib
import io
import unittest

from mvstudy.app import create_review_demo


class StaticReviewContractTest(unittest.TestCase):
    def setUp(self):
        self.client = create_review_demo().test_client()

    def test_rule_categories_versions_and_display_fields(self):
        source = "try:\n    print(missing)\nexcept:\n    pass\n#" + "x" * 121
        response = self.client.post("/api/reviews", json={"source": source})
        self.assertEqual(response.status_code, 201)
        review = response.json
        by_rule = {finding["rule"]: finding for finding in review["findings"]}
        self.assertEqual(set(by_rule), {"python/bare-except", "python/undefined-name", "style/line-length"})
        self.assertEqual(review["rule_version"], "1.0")
        for rule, line, category in (
            ("python/bare-except", 3, "potential_correctness"),
            ("python/undefined-name", 2, "potential_correctness"),
            ("style/line-length", 5, "style"),
        ):
            with self.subTest(rule=rule):
                finding = by_rule[rule]
                self.assertEqual((finding["category"], finding["line_start"], finding["line_end"]),
                                 (category, line, line))
                self.assertEqual(finding["file"], "submission.py")
                for field in ("id", "severity", "title", "description", "suggestion", "confidence"):
                    self.assertTrue(finding[field])
        saved = self.client.get("/api/reviews/" + review["review_id"])
        self.assertEqual(saved.json, review)

    def test_valid_python_is_not_executed_and_returns_empty_findings(self):
        source = 'try:\n    print("do not execute")\nexcept ValueError:\n    pass\n'
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            response = self.client.post("/api/reviews", json={"source": source})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json["findings"], [])
        self.assertIs(response.json["execution_performed"], False)
        self.assertEqual(output.getvalue(), "")

    def test_other_supported_languages_keep_line_length_checks(self):
        for language in ("javascript", "typescript", "java", "c", "cpp"):
            with self.subTest(language=language):
                response = self.client.post("/api/reviews", json={"source": "//" + "x" * 121, "language": language})
                self.assertEqual(response.status_code, 201)
                self.assertEqual(
                    [(item["rule"], item["category"], item["line_start"]) for item in response.json["findings"]],
                    [("style/line-length", "style", 1)],
                )

    def test_c_and_java_flag_missing_semicolons_with_line_numbers(self):
        for language, filename, source in (
            ("c", "submission.c", "int main(void) {\n    return 0\n}\n"),
            ("java", "Submission.java", "class Submission {\n    int threshold = 128\n}\n"),
        ):
            with self.subTest(language=language):
                response = self.client.post("/api/reviews", json={"source": source, "language": language})
                self.assertEqual(response.status_code, 201)
                review = response.json
                self.assertEqual(review["rule_version"], "1.1")
                self.assertIs(review["execution_performed"], False)
                self.assertTrue(any(
                    finding["rule"] == f"{language}/missing-token"
                    and finding["title"] == "可能缺少分号"
                    and finding["line_start"] == 2
                    and finding["file"] == filename
                    for finding in review["findings"]
                ), review["findings"])
                saved = self.client.get("/api/reviews/" + review["review_id"])
                self.assertEqual(saved.json, review)

    def test_c_and_java_report_unclosed_code(self):
        for language, source in (
            ("c", "int main(void) {\n    return 0;\n"),
            ("java", "class Submission {\n    int threshold = 128;\n"),
        ):
            with self.subTest(language=language):
                response = self.client.post("/api/reviews", json={"source": source, "language": language})
                self.assertEqual(response.status_code, 201)
                self.assertTrue(any(
                    finding["rule"] in {f"{language}/missing-token", f"{language}/syntax-error"}
                    and finding["line_start"] >= 1
                    for finding in response.json["findings"]
                ), response.json)

    def test_c_and_java_do_not_treat_comments_and_strings_as_code(self):
        for language, source in (
            ("c", 'int main(void) {\n    const char *text = "}]"; // ({[\n    return 0;\n}\n'),
            ("java", 'class Submission {\n    String text = "}]"; // ({[\n}\n'),
        ):
            with self.subTest(language=language):
                response = self.client.post("/api/reviews", json={"source": source, "language": language})
                self.assertEqual(response.status_code, 201)
                self.assertEqual(response.json["findings"], [])
                self.assertIs(response.json["execution_performed"], False)

    def test_multiline_syntax_range_survives_line_endings_and_lookup(self):
        for language, header in (("c", "int main(void) {"), ("java", "class Test {")):
            for newline in ("\n", "\r\n", "\r"):
                with self.subTest(language=language, newline=newline):
                    source = newline.join((header, "  int a = 1;", "  @@@", "  ???", "  int b = 2;", "}"))
                    review = self.client.post("/api/reviews", json={"language": language, "source": source}).json
                    self.assertEqual(
                        [(f["rule"], f["line_start"], f["line_end"]) for f in review["findings"]],
                        [(f"{language}/syntax-error", 3, 4)],
                    )
                    self.assertEqual(self.client.get("/api/reviews/" + review["review_id"]).json, review)

    def test_syntax_limit_is_reported_only_when_more_findings_exist(self):
        for language, header in (("c", "int main(void) {"), ("java", "class Test {")):
            for count in (19, 20, 21, 35):
                with self.subTest(language=language, count=count):
                    declarations = [f"int x{i} = 1" for i in range(count)]
                    source = "\n".join([header, *declarations, "}", "//" + "x" * 121])
                    review = self.client.post("/api/reviews", json={"language": language, "source": source}).json
                    findings = review["findings"]
                    self.assertEqual([f["line_start"] for f in findings[:-1]], list(range(2, min(count, 20) + 2)))
                    self.assertEqual(findings[-1]["rule"], "style/line-length")
                    self.assertEqual(findings[-1]["line_start"], count + 3)
                    self.assertEqual("前 20 条语法建议" in review["summary"], count > 20)
                    self.assertEqual(self.client.get("/api/reviews/" + review["review_id"]).json, review)

    def test_python_explains_common_syntax_errors_before_name_checks(self):
        for source, line, reason, hint in (
            ("if ready\n    pass", 1, "冒号", "if ready:"),
            ("if ready:\npass", 2, "缩进", "4 个空格"),
            ("print('hello)", 1, "引号", "print('hello')"),
        ):
            with self.subTest(source=source):
                review = self.client.post("/api/reviews", json={"source": source}).json
                finding, = review["findings"]
                self.assertEqual((finding["rule"], finding["line_start"]), ("python/syntax-error", line))
                self.assertIn(reason, finding["description"])
                self.assertIn(hint, finding["suggestion"])

    def test_python_ignores_only_a_leading_utf8_signature(self):
        source = "\ufeff#" + "x" * 119 + "\nprint(missing)"
        finding, = self.client.post("/api/reviews", json={"source": source}).json["findings"]
        self.assertEqual((finding["rule"], finding["line_start"]), ("python/undefined-name", 2))
        invalid = self.client.post("/api/reviews", json={"source": "x = \ufeff1"}).json
        self.assertEqual(invalid["findings"][0]["rule"], "python/syntax-error")
