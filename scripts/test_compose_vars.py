import unittest

import yaml

from scripts.compose_vars import compose_vars, undeclared_vars


class ComposeVarsTest(unittest.TestCase):
    def test_operators_need_declarations(self):
        for op in (":-", "-", ":?", "?", ":+", "+"):
            with self.subTest(op=op):
                text = 'value: "${PORT' + op + '8080}"'
                self.assertEqual(undeclared_vars(text, []), ["PORT"])
                self.assertEqual(undeclared_vars(text, [{"key": "PORT"}]), [])

    def test_values_only(self):
        text = """
# $HEADER
labels:
  "$KEY": "before # $PORT" # $COMMENT
args: ['$$HOSTNAME', '$${TZ}', '$$$LIVE', '$$$$NO', '$9', '${PORT:?required}']
command: |
  echo $PORT_HTTP
  # $BLOCK
url: https://example.org/#$FRAGMENT
"""
        self.assertEqual(compose_vars(text), {"PORT", "PORT_HTTP", "LIVE", "BLOCK", "FRAGMENT"})

    def test_builtin_names_are_exact(self):
        text = "args: $PUID ${PGID} $TZ $UMASK $APP_ID ${AppID} $TZ2 $AppID_x $A $AB $A"
        self.assertEqual(undeclared_vars(text, [{"key": "A"}]), ["AB", "AppID_x", "TZ2"])

    def test_nested_operands_and_aliases(self):
        text = "x: &x ${A:-${B:-$C}}\ny: *x\n---\nz: $_D2"
        self.assertEqual(compose_vars(text), {"A", "B", "C", "_D2"})

    def test_escaped_operand(self):
        self.assertEqual(compose_vars("value: ${PORT:-$${IGNORED}}"), {"PORT"})

    def test_malformed_yaml_fails(self):
        with self.assertRaises(yaml.YAMLError):
            compose_vars("services: [")
