from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.urls import reverse
from .forms import SignupForm, LoginForm, StopForm, ActivityForm, TripForm
from .models import Trip, Stop, Activity

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    else:
        return redirect('login')

def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignupForm()
    return render(request, 'trips/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = authenticate(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            if user:
                login(request, user)
                return redirect('dashboard')
    else:
        form = LoginForm()
    return render(request, 'trips/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    trips = Trip.objects.filter(user=request.user).order_by('-created_at')[:5]
    total_trips = Trip.objects.filter(user=request.user).count()
    total_cost = sum(
        activity.cost for trip in Trip.objects.filter(user=request.user)
        for stop in trip.stops.all()
        for activity in stop.activities.all()
    )
    recent_activities = Activity.objects.filter(stop__trip__user=request.user).order_by('-id')[:5]

    # Check if this is an AJAX request for activities refresh
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render(request, 'trips/dashboard.html', {
            'recent_activities': recent_activities,
        })

    # Additional dashboard data
    upcoming_trips = Trip.objects.filter(
        user=request.user,
        start_date__gte=timezone.now().date()
    ).order_by('start_date')[:3]

    completed_trips = Trip.objects.filter(
        user=request.user,
        end_date__lt=timezone.now().date()
    ).count()

    # Calculate completion percentage
    completion_percentage = 0
    if total_trips > 0:
        completion_percentage = int((completed_trips / total_trips) * 100)

    # Calculate upcoming trips percentage (assuming max 4 upcoming trips for 100%)
    upcoming_percentage = min(len(upcoming_trips) * 25, 100)

    # Category spending breakdown
    category_costs = {}
    for activity in Activity.objects.filter(stop__trip__user=request.user):
        category = activity.get_category_display()
        category_costs[category] = category_costs.get(category, 0) + float(activity.cost)

    # Calculate total spending for all categories
    total_category_spending = sum(category_costs.values())

    # Top destinations
    destination_visits = {}
    for stop in Stop.objects.filter(trip__user=request.user):
        dest = f"{stop.city}, {stop.country}"
        destination_visits[dest] = destination_visits.get(dest, 0) + 1

    top_destinations = sorted(destination_visits.items(), key=lambda x: x[1], reverse=True)[:5]

    # Monthly spending trend (last 6 months)
    from django.db.models import Sum
    from django.db.models.functions import TruncMonth
    import datetime

    six_months_ago = timezone.now() - datetime.timedelta(days=180)
    monthly_spending = Activity.objects.filter(
        stop__trip__user=request.user,
        stop__trip__created_at__gte=six_months_ago
    ).annotate(
        month=TruncMonth('stop__trip__created_at')
    ).values('month').annotate(
        total=Sum('cost')
    ).order_by('month')

    return render(request, 'trips/dashboard.html', {
        'trips': trips,
        'total_trips': total_trips,
        'total_cost': total_cost,
        'recent_activities': recent_activities,
        'upcoming_trips': upcoming_trips,
        'completed_trips': completed_trips,
        'completion_percentage': completion_percentage,
        'upcoming_percentage': upcoming_percentage,
        'category_costs': category_costs,
        'total_category_spending': total_category_spending,
        'top_destinations': top_destinations,
        'monthly_spending': list(monthly_spending),
    })

@login_required
def create_trip(request):
    if request.method == 'POST':
        form = TripForm(request.POST, request.FILES)
        if form.is_valid():
            trip = form.save(commit=False)
            trip.user = request.user
            trip.save()
            
            # Check if this is an AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'message': f'Trip "{trip.name}" created successfully!',
                    'redirect_url': reverse('trip_detail', kwargs={'trip_id': trip.id})
                })
            else:
                return redirect('trip_detail', trip_id=trip.id)
        else:
            # Check if this is an AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'errors': form.errors,
                    'message': 'Please correct the errors below.'
                })
            else:
                messages.error(request, 'Please correct the errors below.')
    else:
        form = TripForm()
    return render(request, 'trips/create_trip.html', {'form': form})

@login_required
def my_trips(request):
    trips = Trip.objects.filter(user=request.user)
    return render(request, 'trips/my_trips.html', {'trips': trips})

@login_required
def trip_detail(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    stops = trip.stops.all()
    return render(request, 'trips/trip_detail.html', {'trip': trip, 'stops': stops})

def public_trip(request, public_id):
    trip = get_object_or_404(Trip, public_id=public_id)
    stops = trip.stops.all()
    return render(request, 'trips/public_trip.html', {'trip': trip, 'stops': stops})

@login_required
def itinerary_builder(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    stop_form = StopForm()
    stops_with_forms = []
    for stop in trip.stops.all():
        stops_with_forms.append((stop, ActivityForm()))
    
    if request.method == 'POST':
        if 'add_stop' in request.POST:
            stop_form = StopForm(request.POST)
            if stop_form.is_valid():
                stop = stop_form.save(commit=False)
                stop.trip = trip
                stop.order = trip.stops.count()
                stop.save()
                return redirect('itinerary_builder', trip_id=trip.id)
        else:
            for stop, _ in stops_with_forms:
                if f'add_activity_{stop.id}' in request.POST:
                    activity_form = ActivityForm(request.POST)
                    if activity_form.is_valid():
                        activity = activity_form.save(commit=False)
                        activity.stop = stop
                        activity.save()
                        return redirect('itinerary_builder', trip_id=trip.id)
    
    stops = trip.stops.all()
    return render(request, 'trips/itinerary_builder.html', {
        'trip': trip, 
        'stops_with_forms': stops_with_forms, 
        'stop_form': stop_form
    })

@login_required
def trip_budget(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    activities = Activity.objects.filter(stop__trip=trip)
    total_cost = sum(activity.cost for activity in activities)
    category_costs = {}
    for activity in activities:
        category_costs[activity.category] = category_costs.get(activity.category, 0) + float(activity.cost)
    return render(request, 'trips/trip_budget.html', {
        'trip': trip,
        'total_cost': total_cost,
        'category_costs': category_costs
    })

@login_required
def delete_trip(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id, user=request.user)
    if request.method == 'POST':
        trip.delete()
        messages.success(request, 'Trip deleted successfully.')
        return redirect('my_trips')
    return render(request, 'trips/delete_trip.html', {'trip': trip})

@login_required
def delete_stop(request, stop_id):
    stop = get_object_or_404(Stop, id=stop_id, trip__user=request.user)
    trip_id = stop.trip.id
    if request.method == 'POST':
        stop.delete()
        messages.success(request, 'Stop deleted successfully.')
        return redirect('itinerary_builder', trip_id=trip_id)
    return render(request, 'trips/delete_stop.html', {'stop': stop})

@login_required
def delete_activity(request, activity_id):
    activity = get_object_or_404(Activity, id=activity_id, stop__trip__user=request.user)
    trip_id = activity.stop.trip.id
    if request.method == 'POST':
        activity.delete()
        messages.success(request, 'Activity deleted successfully.')
        return redirect('itinerary_builder', trip_id=trip_id)
    return render(request, 'trips/delete_activity.html', {'activity': activity})
