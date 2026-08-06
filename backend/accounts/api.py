"""
accounts.api — Story 1.1.

Deliberately thin: DRF's built-in AuthTokenSerializer already does exactly
what the AC needs — validates credentials and raises a generic
ValidationError (-> 400) on failure, with no distinction between "no such
user" and "wrong password". That's the user-enumeration protection the AC
asks for, and it comes for free from DRF rather than something we had to
write ourselves.
"""

from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class LoginView(APIView):
    """POST /api/auth/login/ — see docs/ for the full API contract."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AuthTokenSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)  # invalid -> 400, generic message
        user = serializer.validated_data["user"]

        token, _ = Token.objects.get_or_create(user=user)

        return Response(
            {"token": token.key, "role": user.profile.role},
            status=status.HTTP_200_OK,
        )
