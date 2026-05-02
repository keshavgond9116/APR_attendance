import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import Attendance
from accounts.models import User

@login_required
def dashboard(request):
    # Check if profile is complete, if not redirect to profile creation
    if not request.user.is_profile_complete:
        from django.shortcuts import redirect
        return redirect('profile_create')

    # Get attendance history
    attendances = Attendance.objects.filter(user=request.user).order_by('-date')
    
    # Calculate stats
    total_present = attendances.filter(status='Present').count()
    
    context = {
        'attendances': attendances,
        'total_present': total_present,
    }
    return render(request, 'attendance/dashboard.html', context)

def is_admin(user):
    return user.is_superuser or user.is_staff

@login_required
@user_passes_test(is_admin)
def scanner(request):
    return render(request, 'attendance/scanner.html')

@csrf_exempt
@login_required
@user_passes_test(is_admin)
def mark_attendance(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            qr_code_id = data.get('qr_code_id')
            
            if not qr_code_id:
                return JsonResponse({'status': 'error', 'message': 'Invalid QR Code'})
                
            try:
                user = User.objects.get(qr_code_id=qr_code_id)
            except User.DoesNotExist:
                return JsonResponse({'status': 'error', 'message': 'User not found or invalid QR Code'})
                
            today = timezone.localdate()
            
            # Check if attendance already marked for today
            if Attendance.objects.filter(user=user, date=today).exists():
                return JsonResponse({
                    'status': 'warning', 
                    'message': f'Attendance for {user.get_full_name() or user.username} is already marked for today.'
                })
                
            # Mark attendance
            Attendance.objects.create(user=user, date=today, status='Present')
            
            return JsonResponse({
                'status': 'success', 
                'message': f'Attendance marked for {user.get_full_name() or user.username}'
            })
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
            
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    today = timezone.localdate()
    
    # Stats
    total_employees = User.objects.filter(is_profile_complete=True).count()
    present_today = Attendance.objects.filter(date=today, status='Present').count()
    absent_today = total_employees - present_today if total_employees > present_today else 0
    
    # Recent Logs
    recent_logs = Attendance.objects.all().order_by('-date', '-time_in')[:50]
    
    context = {
        'total_employees': total_employees,
        'present_today': present_today,
        'absent_today': absent_today,
        'recent_logs': recent_logs,
    }
    return render(request, 'attendance/admin_dashboard.html', context)
