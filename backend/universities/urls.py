from rest_framework.routers import DefaultRouter

from universities.api import HackathonCohortViewSet, UniversityViewSet

router = DefaultRouter()
router.register("universities", UniversityViewSet, basename="university")
router.register("cohorts", HackathonCohortViewSet, basename="cohort")

urlpatterns = router.urls
