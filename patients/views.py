from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Patient, Treatment
from .serializers import PatientSerializer, TreatmentSerializer


class PatientViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet
):
    queryset = Patient.objects.all().order_by("id")
    serializer_class = PatientSerializer
    filterset_fields = ["identification", "last_name"]
    http_method_names = ["get", "post", "patch", "head", "options"]

    @action(
        detail=True,
        methods=["get"],
        url_path="active-treatment"
    )
    def active_treatment(self, request, pk=None):
        patient = self.get_object()

        treatment = patient.treatments.filter(
            status=Treatment.Status.ACTIVE
        ).first()

        if treatment is None:
            return Response(
                {
                    "has_active_treatment": False,
                    "treatment": None
                },
                status=status.HTTP_200_OK
            )

        serializer = TreatmentSerializer(treatment)

        return Response(
            {
                "has_active_treatment": True,
                "treatment": serializer.data
            },
            status=status.HTTP_200_OK
        )


class TreatmentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet
):
    queryset = Treatment.objects.all().order_by("id")
    serializer_class = TreatmentSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]