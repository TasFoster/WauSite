from rest_framework import serializers

from .models import Report


class ReportSerializer(serializers.ModelSerializer):
    reporter = serializers.CharField(source="reporter.username", read_only=True)

    class Meta:
        model = Report
        fields = ("id", "reporter", "target_type", "target_id", "reason",
                  "status", "created_at")
        read_only_fields = ("status",)
