from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import TaskInputSerializer
from . import scoring

class AnalyzeTasksView(APIView):
    """
    POST /api/tasks/analyze/
    Body: { "tasks": [ ... ], "strategy": "smart_balance" }
    Returns scored tasks sorted by score.
    """
    def post(self, request):
        payload = request.data
        tasks = payload.get("tasks")
        strategy = payload.get("strategy", "smart_balance")

        if tasks is None:
            return Response({"detail": "Provide 'tasks' array in JSON body."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = TaskInputSerializer(data=tasks, many=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        result = scoring.score_tasks(serializer.validated_data, strategy=strategy)
        return Response(result)


class SuggestTasksView(APIView):
    """
    POST /api/tasks/suggest/
    Body: { "tasks": [ ... ], "strategy": "smart_balance" }
    Returns top 3 suggested tasks with human-readable reasons.
    """
    def post(self, request):
        payload = request.data
        tasks = payload.get("tasks")
        strategy = payload.get("strategy", "smart_balance")

        if tasks is None:
            return Response({"detail": "Provide 'tasks' array in JSON body."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = TaskInputSerializer(data=tasks, many=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        suggestions = scoring.suggest_top(serializer.validated_data, strategy=strategy, top_n=3)
        return Response(suggestions)
