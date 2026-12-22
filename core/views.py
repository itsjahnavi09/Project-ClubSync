
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from clubs.models import MemberProfile


@login_required
def dashboard(request):

    dashboards = {
        "ADMIN": {
            "heading": "Administrator Dashboard",
            "features": [
                ("User Management", "Manage members and roles"),
                ("Club Management", "Manage club settings"),
                ("Security Alerts", "Monitor unusual activities"),
                ("Reports", "View club reports"),
            ],
        },

        "COORDINATOR": {
            "heading": "Coordinator Dashboard",
            "features": [
                ("Events", "Create and manage events"),
                ("Attendance", "Track participation"),
                ("Projects", "Manage projects and tasks"),
                ("Equipment", "Manage inventory requests"),
            ],
        },

        "MEMBER": {
            "heading": "Member Dashboard",
            "features": [
                ("My Events", "View upcoming events"),
                ("My Projects", "View assigned projects"),
                ("My Tasks", "Track assigned tasks"),
                ("Equipment", "Request club equipment"),
            ],
        },
    }

    context = dashboards.get(
        request.user.role,
        dashboards["MEMBER"]
    )

    return render(request, "core/dashboard.html", context)



@login_required
def members(request):
    members_list = MemberProfile.objects.select_related('user').all()

    return render(request, 'core/members.html', {
        'members': members_list
    })

