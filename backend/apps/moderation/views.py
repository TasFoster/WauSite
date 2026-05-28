from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .models import Report
from .serializers import ReportSerializer


class ReportViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                    viewsets.GenericViewSet):
    serializer_class = ReportSerializer
    filterset_fields = ["status", "target_type"]

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated()]
        return [IsAdminUser()]

    def get_queryset(self):
        # Staff see all reports; regular users only their own (create-only UX).
        if self.request.user.is_staff:
            return Report.objects.select_related("reporter")
        return Report.objects.filter(reporter=self.request.user)

    def perform_create(self, serializer):
        serializer.save(reporter=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def resolve(self, request, pk=None):
        report = self.get_object()
        report.status = request.data.get("status", Report.Status.RESOLVED)
        report.resolved_by = request.user
        report.save(update_fields=["status", "resolved_by", "updated_at"])
        return Response(ReportSerializer(report).data)
