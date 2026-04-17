from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


class ContrainteViolationError(Exception):
    """Exception levée quand une contrainte dure est violée lors d'une affectation."""
    def __init__(self, message, code=None, details=None):
        self.message = message
        self.code = code or 'CONTRAINTE_VIOLEE'
        self.details = details or {}
        super().__init__(message)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if isinstance(exc, ContrainteViolationError):
        return Response(
            {
                'error': True,
                'code': exc.code,
                'message': exc.message,
                'details': exc.details,
            },
            status=status.HTTP_409_CONFLICT
        )

    if response is not None:
        response.data = {
            'error': True,
            'code': 'ERREUR_VALIDATION',
            'message': 'Données invalides.',
            'details': response.data,
        }

    return response
