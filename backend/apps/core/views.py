from django.http import JsonResponse
from django.views.generic import TemplateView
from django_ratelimit.decorators import ratelimit


class LandingView(TemplateView):
    """Branded project signature for Ibihub Bridge."""

    template_name = "home.html"


@ratelimit(key="ip", rate="120/m", method="GET")
def health(request):
    return JsonResponse({"status": "ok"})
