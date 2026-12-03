import unittest

from core.tool_registry import ToolRegistry


class TestFeatureContracts(unittest.TestCase):
    def test_all_registered_tools_are_discoverable_and_have_execution_metadata(self):
        registry = ToolRegistry()
        for tool in registry.list_all_tools():
            with self.subTest(tool=tool.name):
                self.assertIs(registry.get_tool(tool.name), tool)
                self.assertIn(tool, registry.get_tools_by_category(tool.category))
                self.assertTrue(tool.description.strip())
                self.assertTrue(tool.supported_os)
                self.assertTrue(tool.verification_strategy)
                self.assertGreater(tool.timeout_sec, 0)
                if tool.risk_level == "HIGH" or tool.requires_confirmation:
                    self.assertFalse(registry.is_action_permitted(tool.name)[0])
                    self.assertTrue(registry.is_action_permitted(tool.name, confirmed=True)[0])
