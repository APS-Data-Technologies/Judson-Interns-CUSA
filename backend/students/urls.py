from rest_framework.routers import DefaultRouter

from students.api import ActivityLogViewSet, StudentViewSet

router = DefaultRouter()
router.register("students", StudentViewSet, basename="student")
router.register("activity-log", ActivityLogViewSet, basename="activity-log")

urlpatterns = router.urls
