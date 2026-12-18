from datetime import date

from rest_framework import serializers

from .models import Patient, Treatment


# Serializer encargado de convertir objetos Patient
# a JSON y también de validar los datos recibidos por la API.
class PatientSerializer(serializers.ModelSerializer):

    class Meta:
        # Indicamos qué modelo de Django vamos a serializar.
        model = Patient

        # Estos son los campos que la API podrá recibir/devolver.
        fields = [
            "id",
            "identification",
            "first_name",
            "last_name",
            "birth_date",
            "created_at",
        ]

        # Estos campos solamente se pueden consultar.
        # El usuario no los puede enviar para modificarlos.
        read_only_fields = ["id", "created_at"]

    # Validación personalizada para la fecha de nacimiento.
    # DRF ejecuta este método cuando recibe birth_date.
    def validate_birth_date(self, value):

        # Comparamos la fecha recibida con la fecha actual.
        # Una fecha de nacimiento no puede estar en el futuro.
        if value > date.today():

            # Si es futura, devolvemos un error 400 desde la API.
            raise serializers.ValidationError(
                "La fecha de nacimiento no puede ser futura."
            )

        # Si la fecha es válida, la devolvemos para continuar
        # con el proceso de creación o actualización.
        return value
    
    # Verificamos que todos los caracteres sean números.
    def validate_identification(self, value):

        # La identificación debe estar compuesta únicamente
        # por caracteres numéricos.
        if not value.isdigit():
            raise serializers.ValidationError(
                "El número de identificación solo puede contener números."
            )

        return value


# Serializer encargado de convertir objetos Treatment
# a JSON y validar los datos de los tratamientos.
class TreatmentSerializer(serializers.ModelSerializer):

    class Meta:
        # Indicamos que este serializer trabaja con Treatment.
        model = Treatment

        # Campos que la API puede recibir/devolver.
        fields = [
            "id",
            "patient",
            "name",
            "start_date",
            "end_date",
            "status",
            "created_at",
        ]

        # Estos campos son generados automáticamente
        # y no deben ser modificados desde la API.
        read_only_fields = ["id", "created_at"]

    # Validación general del tratamiento.
    # Aquí podemos validar relaciones entre varios campos.
    def validate(self, attrs):

        # Obtenemos la fecha de inicio enviada.
        start_date = attrs.get("start_date")

        # Obtenemos la fecha de finalización enviada.
        end_date = attrs.get("end_date")

        # Comprobamos que, si ambas fechas existen,
        # la fecha final no sea anterior a la fecha inicial.
        if start_date and end_date and end_date < start_date:

            # Si las fechas son inválidas, generamos un error
            # de validación que la API devolverá como 400 Bad Request.
            raise serializers.ValidationError(
                "La fecha de finalización no puede ser anterior "
                "a la fecha de inicio."
            )

        # Si todo es correcto, devolvemos los datos validados.
        return attrs