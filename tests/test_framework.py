import unittest

from src.organizations import (
    SingleOrganization,
    SequentialOrganization,
    HierarchicalOrganization,
    PeerOrganization,
    BlackboardOrganization,
    build_organization,
)
from src.problem_loader import load_problem
from src.domain_tools import DomainTools


class FakeAgent:
    def __init__(self, name):
        self.name = name
        self.calls = []

    def run(self, task):
        self.calls.append(task)
        return f"{self.name} result"


class FrameworkTests(unittest.TestCase):
    def test_load_both_problems(self):
        self.assertEqual(load_problem("conference")["id"], "conference")
        self.assertEqual(load_problem("university_course")["id"], "university_course")

    def test_sequential_passes_previous_output(self):
        a, b = FakeAgent("a"), FakeAgent("b")
        result = SequentialOrganization([a, b]).run("initial task")
        self.assertEqual(result, "b result")
        self.assertIn("a result", b.calls[0])

    def test_single_uses_first_agent(self):
        a, b = FakeAgent("a"), FakeAgent("b")
        SingleOrganization([a, b]).run("task")
        self.assertEqual(len(a.calls), 1)
        self.assertEqual(len(b.calls), 0)

    def test_other_organizations_are_constructible(self):
        agents = [FakeAgent("manager"), FakeAgent("worker1"), FakeAgent("worker2")]
        for name in ["hierarchical", "peer", "blackboard"]:
            organization = build_organization(name, agents)
            self.assertIsNotNone(organization)

    def test_domain_tools(self):
        self.assertEqual(DomainTools.calculate_catering_cost(80, 12), 960)
        self.assertTrue(DomainTools.check_room_capacity(80, 100))
        self.assertFalse(DomainTools.check_room_capacity(80, 50))
        self.assertTrue(DomainTools.check_budget(4960, 5000))
        self.assertEqual(DomainTools.calculate_course_hours(8, 4), 32)


if __name__ == "__main__":
    unittest.main()
