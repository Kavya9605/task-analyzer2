from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from .scoring import score_tasks, suggest_top

class ScoringUnitTests(TestCase):
    def test_basic_scoring_order(self):
        tasks = [
            {"id":1,"title":"A","due_date":None,"estimated_hours":2,"importance":8,"dependencies":[]},
            {"id":2,"title":"B","due_date":None,"estimated_hours":8,"importance":5,"dependencies":[]}
        ]
        r = score_tasks(tasks)
        self.assertEqual(len(r["results"]), 2)
        self.assertTrue(r["results"][0]["score"] >= r["results"][1]["score"])

    def test_past_due_prioritised(self):
        tasks = [
            {"id":1,"title":"Past","due_date":"2000-01-01","estimated_hours":5,"importance":5,"dependencies":[]},
            {"id":2,"title":"Future","due_date":"2100-01-01","estimated_hours":1,"importance":5,"dependencies":[]}
        ]
        r = score_tasks(tasks)
        # past due task should rank higher
        self.assertEqual(r["results"][0]["id"], 1)

    def test_suggestions_return_three(self):
        tasks = [
            {"id":1,"title":"Quick","due_date":None,"estimated_hours":1,"importance":4,"dependencies":[]},
            {"id":2,"title":"Important","due_date":None,"estimated_hours":8,"importance":10,"dependencies":[]},
            {"id":3,"title":"Normal","due_date":None,"estimated_hours":4,"importance":5,"dependencies":[]},
            {"id":4,"title":"Extra","due_date":None,"estimated_hours":2,"importance":3,"dependencies":[]}
        ]
        s = suggest_top(tasks, top_n=3)
        self.assertTrue(len(s["suggestions"]) == 3)
