
from .models import ActivityLog


TRACKED_ACTIONS = {
    'create_event',
    'join_event',
    'manage_attendance',
    'pdf_attendance',
    'add_member',
    'edit_member',
    'create_project',
    'edit_project',
    'add_task',
    'edit_task',
    'update_task_status',
    'add_equipment',
    'edit_equipment',
    'request_equipment',
    'manage_equipment_request',
}


class ActivityLoggingMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if not request.user.is_authenticated:
            return response

        route = ''
        if request.resolver_match:
            route = request.resolver_match.view_name or ''

        if response.status_code == 403:
            ActivityLog.objects.create(
                user=request.user,
                username=request.user.username,
                event_type='ACCESS_DENIED',
                action_name=route[:100]
            )

        elif (
            request.method == 'POST'
            and response.status_code in [200, 201, 302, 303]
            and route in TRACKED_ACTIONS
        ):
            ActivityLog.objects.create(
                user=request.user,
                username=request.user.username,
                event_type='ACTION',
                action_name=route
            )

        return response
