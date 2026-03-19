# views.py
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import *
from django.db.models import Count
from django.core.paginator import Paginator
from .forms import *
from django.db.models import Q
from django.db.models import Sum, Q
from datetime import datetime, timedelta
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.forms import PasswordChangeForm
from django.db.models import Sum, Q, Avg  

def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_superuser or user.is_staff or getattr(user, 'is_admin', False):
                login(request, user)
                return redirect('app:admin_dashboard')
            else:
                messages.error(request, 'You are not authorized as an admin.')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'login.html')

@login_required(login_url='app:admin_login')
def admin_dashboard(request):
    """Admin dashboard view"""
    
    # Get statistics
    total_waybills = TruckWayBill.objects.count()
    total_waybills_out = TruckWayBillOut.objects.count()
    total_companies = Company.objects.count()
    total_drivers = Driver.objects.count()
    total_cities = City.objects.count()
    total_cars = Car.objects.count()
    
    # Get recent items
    recent_waybills = TruckWayBill.objects.select_related(
        'fromCity', 'toCity', 'Comapny', 'Driver'
    ).order_by('-created_at')[:10]
    
    recent_waybills_out = TruckWayBillOut.objects.select_related(
        'fromCity', 'toCity', 'Comapny'
    ).order_by('-created_at')[:10]
    
    recent_companies = Company.objects.select_related('User').annotate(
        waybill_count=Count('HisCompany'),
        waybill_out_count=Count('HisCompanyOut')
    ).order_by('-User__date_joined')[:5]
    
    recent_drivers = Driver.objects.order_by('-id')[:5]
    recent_cars = Car.objects.select_related('hisdriver').order_by('-id')[:5]
    recent_cities = City.objects.order_by('-id')[:5]
    
    context = {
        'total_waybills': total_waybills,
        'total_waybills_out': total_waybills_out,
        'total_companies': total_companies,
        'total_drivers': total_drivers,
        'total_cities': total_cities,
        'total_cars': total_cars,
        'recent_waybills': recent_waybills,
        'recent_waybills_out': recent_waybills_out,
        'recent_companies': recent_companies,
        'recent_drivers': recent_drivers,
        'recent_cars': recent_cars,
        'recent_cities': recent_cities,
    }
    
    return render(request, 'admin_dashboard.html', context)

@login_required(login_url='app:admin_login')
def admin_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('app:admin_login')

@login_required(login_url='app:admin_login')
def company_list(request):
    """View to list all companies"""
    companies = Company.objects.select_related('User').all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        companies = companies.filter(
            Q(name__icontains=search_query) |
            Q(User__username__icontains=search_query) |
            Q(User__email__icontains=search_query)
        )
    
    # Get statistics
    total_companies = companies.count()
    total_waybills = TruckWayBill.objects.count()
    total_waybills_out = TruckWayBillOut.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    
    # Pagination
    paginator = Paginator(companies, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_companies': total_companies,
        'total_waybills': total_waybills,
        'total_waybills_out': total_waybills_out,
        'active_users': active_users,
    }
    return render(request, 'companies/company_list.html', context)
@login_required(login_url='app:admin_login')
def company_detail(request, pk):
    """View to show company details"""
    company = get_object_or_404(Company.objects.select_related('User'), pk=pk)
    
    # Get related data
    truck_waybills = company.HisCompany.all()[:5]  # Last 5 waybills
    truck_waybills_out = company.HisCompanyOut.all()[:5]  # Last 5 out waybills
    
    context = {
        'company': company,
        'truck_waybills': truck_waybills,
        'truck_waybills_out': truck_waybills_out,
        'total_waybills': company.HisCompany.count(),
        'total_waybills_out': company.HisCompanyOut.count()
    }
    return render(request, 'companies/company_detail.html', context)

@login_required(login_url='app:admin_login')
def company_create(request):
    """View to create a new company"""
    if request.method == 'POST':
        form = CompanyForm(request.POST)
        if form.is_valid():
            company = form.save()
            messages.success(request, f'Company "{company.name}" created successfully.')
            return redirect('app:company_detail', pk=company.pk)
    else:
        form = CompanyForm()
    
    context = {
        'form': form,
        'title': 'Create New Company'
    }
    return render(request, 'companies/company_form.html', context)

@login_required(login_url='app:admin_login')
def company_update(request, pk):
    """View to update an existing company"""
    company = get_object_or_404(Company, pk=pk)
    
    if request.method == 'POST':
        form = CompanyForm(request.POST, instance=company)
        if form.is_valid():
            company = form.save()
            messages.success(request, f'Company "{company.name}" updated successfully.')
            return redirect('app:company_detail', pk=company.pk)
    else:
        form = CompanyForm(instance=company)
    
    context = {
        'form': form,
        'title': f'Edit Company: {company.name}',
        'company': company
    }
    return render(request, 'companies/company_form.html', context)

@login_required(login_url='app:admin_login')
def company_delete(request, pk):
    """View to delete a company"""
    company = get_object_or_404(Company, pk=pk)
    
    if request.method == 'POST':
        company_name = company.name
        user = company.User
        
        # Delete user and company (cascade will handle company)
        user.delete()
        messages.success(request, f'Company "{company_name}" deleted successfully.')
        return redirect('app:company_list')
    
    context = {
        'company': company
    }
    return render(request, 'companies/company_confirm_delete.html', context)


@login_required(login_url='app:admin_login')
def driver_list(request):
    """View to list all drivers"""
    drivers = Driver.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        drivers = drivers.filter(
            Q(fullname__icontains=search_query) |
            Q(idNumber__icontains=search_query) |
            Q(Nationality__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    # Get statistics
    total_drivers = drivers.count()
    drivers_with_cars = Driver.objects.filter(driver_Car__isnull=False).distinct().count()
    
    # Pagination
    paginator = Paginator(drivers, 10)  # Show 10 drivers per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_drivers': total_drivers,
        'drivers_with_cars': drivers_with_cars,
    }
    return render(request, 'drivers/driver_list.html', context)

@login_required(login_url='app:admin_login')
def driver_detail(request, pk):
    """View to show driver details with date filtering"""
    driver = get_object_or_404(Driver, pk=pk)
    
    # Get date range from request
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    # Default to last 30 days if no dates provided
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    if not end_date:
        end_date = datetime.now().strftime('%Y-%m-%d')
    
    # Base queryset for waybills
    waybills_query = TruckWayBill.objects.filter(Driver=driver)
    
    # Apply date filter
    if start_date and end_date:
        waybills_query = waybills_query.filter(
            created_at__date__gte=start_date,
            created_at__date__lte=end_date
        )
    
    # Get filtered waybills for display
    waybills = waybills_query.select_related(
        'fromCity', 'toCity', 'Comapny'
    ).order_by('-created_at')
    
    # Get all waybills for calculations (within date range)
    all_waybills = waybills_query.all()
    
    # Calculate statistics
    total_waybills = all_waybills.count()
    total_distance = all_waybills.aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
    total_costs = all_waybills.aggregate(Sum('Cost'))['Cost__sum'] or 0
    
    # Get About settings for calculations
    about_settings = about.objects.first()
    price_per_km = about_settings.priceforKM if about_settings else 1.0
    percent = about_settings.Percent if about_settings else 10.0
    
    # Calculate fuel cost (assuming $0.5 per km as example - adjust as needed)
    fuel_price_per_km = 0.5  # You can make this configurable
    total_fuel_cost = total_distance * fuel_price_per_km
    
    # Calculate driver salary
    # Salary = (Total Costs - (Total Distance * Price per KM)) * (Percent / 100)
    base_transport_cost = total_distance * price_per_km
    profit = total_costs - base_transport_cost
    driver_salary = profit * (percent / 100)
    
    # Get cars assigned to driver
    cars = driver.driver_Car.all()
    
    # Get date range options for quick filters
    today = datetime.now().date()
    date_options = {
        'today': today.strftime('%Y-%m-%d'),
        'yesterday': (today - timedelta(days=1)).strftime('%Y-%m-%d'),
        'week_ago': (today - timedelta(days=7)).strftime('%Y-%m-%d'),
        'month_ago': (today - timedelta(days=30)).strftime('%Y-%m-%d'),
        'three_months_ago': (today - timedelta(days=90)).strftime('%Y-%m-%d'),
    }
    
    context = {
        'driver': driver,
        'cars': cars,
        'waybills': waybills[:20],  # Last 20 waybills
        'total_cars': cars.count(),
        'total_waybills': total_waybills,
        'total_distance': total_distance,
        'total_costs': total_costs,
        'base_transport_cost': base_transport_cost,
        'profit': profit,
        'driver_salary': driver_salary,
        'total_fuel_cost': total_fuel_cost,
        'price_per_km': price_per_km,
        'percent': percent,
        'start_date': start_date,
        'end_date': end_date,
        'date_options': date_options,
        'fuel_price_per_km': fuel_price_per_km,
    }
    return render(request, 'drivers/driver_detail.html', context)

@login_required(login_url='app:admin_login')
def driver_create(request):
    """View to create a new driver"""
    if request.method == 'POST':
        form = DriverForm(request.POST)
        if form.is_valid():
            driver = form.save()
            messages.success(request, f'Driver "{driver.fullname}" created successfully.')
            return redirect('app:driver_detail', pk=driver.pk)
    else:
        form = DriverForm()
    
    context = {
        'form': form,
        'title': 'Create New Driver'
    }
    return render(request, 'drivers/driver_form.html', context)

@login_required(login_url='app:admin_login')
def driver_update(request, pk):
    """View to update an existing driver"""
    driver = get_object_or_404(Driver, pk=pk)
    
    if request.method == 'POST':
        form = DriverForm(request.POST, instance=driver)
        if form.is_valid():
            driver = form.save()
            messages.success(request, f'Driver "{driver.fullname}" updated successfully.')
            return redirect('app:driver_detail', pk=driver.pk)
    else:
        form = DriverForm(instance=driver)
    
    context = {
        'form': form,
        'title': f'Edit Driver: {driver.fullname}',
        'driver': driver
    }
    return render(request, 'drivers/driver_form.html', context)

@login_required(login_url='app:admin_login')
def driver_delete(request, pk):
    """View to delete a driver"""
    driver = get_object_or_404(Driver, pk=pk)
    
    # Check if driver has associated records
    has_cars = driver.driver_Car.exists()
    has_waybills = TruckWayBill.objects.filter(Driver=driver).exists()
    
    if request.method == 'POST':
        driver_name = driver.fullname
        driver.delete()
        messages.success(request, f'Driver "{driver_name}" deleted successfully.')
        return redirect('app:driver_list')
    
    context = {
        'driver': driver,
        'has_cars': has_cars,
        'has_waybills': has_waybills,
        'total_cars': driver.driver_Car.count(),
        'total_waybills': TruckWayBill.objects.filter(Driver=driver).count(),
    }
    return render(request, 'drivers/driver_confirm_delete.html', context)


@login_required(login_url='app:admin_login')
def car_list(request):
    """View to list all cars"""
    cars = Car.objects.select_related('hisdriver').all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        cars = cars.filter(
            Q(kind__icontains=search_query) |
            Q(IDCar__icontains=search_query) |
            Q(hisdriver__fullname__icontains=search_query)
        )
    
    # Get statistics
    total_cars = cars.count()
    assigned_cars = Car.objects.filter(hisdriver__isnull=False).count()
    available_cars = Car.objects.filter(hisdriver__isnull=True).count()
    
    # Pagination
    paginator = Paginator(cars, 10)  # Show 10 cars per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_cars': total_cars,
        'assigned_cars': assigned_cars,
        'available_cars': available_cars,
    }
    return render(request, 'cars/car_list.html', context)

@login_required(login_url='app:admin_login')
def car_detail(request, pk):
    """View to show car details"""
    car = get_object_or_404(Car.objects.select_related('hisdriver'), pk=pk)
    
    # Get related data - find waybills that used this car
    # Note: TruckWayBill doesn't have direct car relation, but we can show info
    # You might need to adjust this based on your actual relations
    waybills_out = TruckWayBillOut.objects.filter(
        IDCar=car.IDCar, 
        kindCar=car.kind
    ).select_related('fromCity', 'toCity', 'Comapny')[:10]
    
    context = {
        'car': car,
        'waybills_out': waybills_out,
        'total_waybills_out': waybills_out.count(),
        'driver': car.hisdriver,
    }
    return render(request, 'cars/car_detail.html', context)

@login_required(login_url='app:admin_login')
def car_create(request):
    """View to create a new car"""
    if request.method == 'POST':
        form = CarForm(request.POST)
        if form.is_valid():
            car = form.save()
            messages.success(request, f'Car "{car.kind} - {car.IDCar}" created successfully.')
            return redirect('app:car_detail', pk=car.pk)
    else:
        form = CarForm()
    
    # Get available drivers for statistics
    available_drivers = Driver.objects.filter(driver_Car__isnull=True).count()
    total_drivers = Driver.objects.count()
    
    context = {
        'form': form,
        'title': 'Create New Car',
        'available_drivers': available_drivers,
        'total_drivers': total_drivers,
    }
    return render(request, 'cars/car_form.html', context)

@login_required(login_url='app:admin_login')
def car_update(request, pk):
    """View to update an existing car"""
    car = get_object_or_404(Car, pk=pk)
    
    if request.method == 'POST':
        form = CarForm(request.POST, instance=car)
        if form.is_valid():
            car = form.save()
            messages.success(request, f'Car "{car.kind} - {car.IDCar}" updated successfully.')
            return redirect('app:car_detail', pk=car.pk)
    else:
        form = CarForm(instance=car)
    
    context = {
        'form': form,
        'title': f'Edit Car: {car.kind} - {car.IDCar}',
        'car': car
    }
    return render(request, 'cars/car_form.html', context)

@login_required(login_url='app:admin_login')
def car_delete(request, pk):
    """View to delete a car"""
    car = get_object_or_404(Car, pk=pk)
    
    # Check if car has been used in any waybills
    waybills_out_count = TruckWayBillOut.objects.filter(
        IDCar=car.IDCar, 
        kindCar=car.kind
    ).count()
    
    if request.method == 'POST':
        car_info = f"{car.kind} - {car.IDCar}"
        car.delete()
        messages.success(request, f'Car "{car_info}" deleted successfully.')
        return redirect('app:car_list')
    
    context = {
        'car': car,
        'has_waybills': waybills_out_count > 0,
        'waybills_count': waybills_out_count,
        'has_driver': car.hisdriver is not None,
        'driver_name': car.hisdriver.fullname if car.hisdriver else None,
    }
    return render(request, 'cars/car_confirm_delete.html', context)

@login_required(login_url='app:admin_login')
def assign_driver(request, pk):
    """View to assign a driver to a car"""
    car = get_object_or_404(Car, pk=pk)
    
    if request.method == 'POST':
        driver_id = request.POST.get('driver_id')
        if driver_id:
            try:
                driver = Driver.objects.get(pk=driver_id)
                # Check if driver already has a car
                if driver.driver_Car.exists():
                    messages.error(request, f'Driver "{driver.fullname}" already has an assigned car.')
                else:
                    car.hisdriver = driver
                    car.save()
                    messages.success(request, f'Driver "{driver.fullname}" assigned to car successfully.')
            except Driver.DoesNotExist:
                messages.error(request, 'Driver not found.')
        else:
            # Remove driver assignment
            car.hisdriver = None
            car.save()
            messages.success(request, 'Driver unassigned from car successfully.')
        
        return redirect('app:car_detail', pk=car.pk)
    
    # Get available drivers (those without cars)
    available_drivers = Driver.objects.filter(driver_Car__isnull=True)
    
    context = {
        'car': car,
        'available_drivers': available_drivers,
    }
    return render(request, 'cars/assign_driver.html', context)


@login_required(login_url='app:admin_login')
def city_list(request):
    """View to list all cities"""
    cities = City.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        cities = cities.filter(
            Q(name__icontains=search_query)
        )
    
    # Get statistics
    total_cities = cities.count()
    cities_with_coordinates = City.objects.exclude(latitude__isnull=True, longitude__isnull=True).count()
    
    # Get usage statistics for each city
    for city in cities:
        city.from_waybills_count = TruckWayBill.objects.filter(fromCity=city).count()
        city.to_waybills_count = TruckWayBill.objects.filter(toCity=city).count()
        city.from_waybills_out_count = TruckWayBillOut.objects.filter(fromCity=city).count()
        city.to_waybills_out_count = TruckWayBillOut.objects.filter(toCity=city).count()
        city.total_usage = (city.from_waybills_count + city.to_waybills_count + 
                           city.from_waybills_out_count + city.to_waybills_out_count)
    
    # Pagination
    paginator = Paginator(cities, 10)  # Show 10 cities per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_cities': total_cities,
        'cities_with_coordinates': cities_with_coordinates,
    }
    return render(request, 'cities/city_list.html', context)

@login_required(login_url='app:admin_login')
def city_detail(request, pk):
    """View to show city details"""
    city = get_object_or_404(City, pk=pk)
    
    # Get related waybills
    from_waybills = TruckWayBill.objects.filter(fromCity=city).select_related(
        'toCity', 'Comapny', 'Driver'
    ).order_by('-created_at')[:10]
    
    to_waybills = TruckWayBill.objects.filter(toCity=city).select_related(
        'fromCity', 'Comapny', 'Driver'
    ).order_by('-created_at')[:10]
    
    from_waybills_out = TruckWayBillOut.objects.filter(fromCity=city).select_related(
        'toCity', 'Comapny'
    ).order_by('-created_at')[:10]
    
    to_waybills_out = TruckWayBillOut.objects.filter(toCity=city).select_related(
        'fromCity', 'Comapny'
    ).order_by('-created_at')[:10]
    
    # Get statistics
    context = {
        'city': city,
        'from_waybills': from_waybills,
        'to_waybills': to_waybills,
        'from_waybills_out': from_waybills_out,
        'to_waybills_out': to_waybills_out,
        'total_from_waybills': TruckWayBill.objects.filter(fromCity=city).count(),
        'total_to_waybills': TruckWayBill.objects.filter(toCity=city).count(),
        'total_from_waybills_out': TruckWayBillOut.objects.filter(fromCity=city).count(),
        'total_to_waybills_out': TruckWayBillOut.objects.filter(toCity=city).count(),
        'total_waybills': (TruckWayBill.objects.filter(fromCity=city).count() + 
                          TruckWayBill.objects.filter(toCity=city).count()),
        'total_waybills_out': (TruckWayBillOut.objects.filter(fromCity=city).count() + 
                              TruckWayBillOut.objects.filter(toCity=city).count()),
    }
    return render(request, 'cities/city_detail.html', context)

@login_required(login_url='app:admin_login')
def city_create(request):
    """View to create a new city"""
    if request.method == 'POST':
        form = CityForm(request.POST)
        if form.is_valid():
            city = form.save()
            messages.success(request, f'City "{city.name}" created successfully.')
            return redirect('app:city_detail', pk=city.pk)
    else:
        form = CityForm()
    
    context = {
        'form': form,
        'title': 'Create New City'
    }
    return render(request, 'cities/city_form.html', context)

@login_required(login_url='app:admin_login')
def city_update(request, pk):
    """View to update an existing city"""
    city = get_object_or_404(City, pk=pk)
    
    if request.method == 'POST':
        form = CityForm(request.POST, instance=city)
        if form.is_valid():
            city = form.save()
            messages.success(request, f'City "{city.name}" updated successfully.')
            return redirect('app:city_detail', pk=city.pk)
    else:
        form = CityForm(instance=city)
    
    context = {
        'form': form,
        'title': f'Edit City: {city.name}',
        'city': city
    }
    return render(request, 'cities/city_form.html', context)

@login_required(login_url='app:admin_login')
def city_delete(request, pk):
    """View to delete a city"""
    city = get_object_or_404(City, pk=pk)
    
    # Check if city is used in any waybills
    from_waybills_count = TruckWayBill.objects.filter(fromCity=city).count()
    to_waybills_count = TruckWayBill.objects.filter(toCity=city).count()
    from_waybills_out_count = TruckWayBillOut.objects.filter(fromCity=city).count()
    to_waybills_out_count = TruckWayBillOut.objects.filter(toCity=city).count()
    
    total_usage = (from_waybills_count + to_waybills_count + 
                   from_waybills_out_count + to_waybills_out_count)
    
    if request.method == 'POST':
        city_name = city.name
        city.delete()
        messages.success(request, f'City "{city_name}" deleted successfully.')
        return redirect('app:city_list')
    
    context = {
        'city': city,
        'total_usage': total_usage,
        'from_waybills_count': from_waybills_count,
        'to_waybills_count': to_waybills_count,
        'from_waybills_out_count': from_waybills_out_count,
        'to_waybills_out_count': to_waybills_out_count,
        'has_waybills': total_usage > 0,
    }
    return render(request, 'cities/city_confirm_delete.html', context)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Avg, Count
from django.utils import timezone
from datetime import timedelta
from .models import TruckWayBill, City, Company, Driver
from .forms import TruckWayBillForm, TruckWayBillFilterForm

@login_required(login_url='app:admin_login')
def waybill_list(request):
    """View to list all waybills"""
    waybills = TruckWayBill.objects.select_related(
        'fromCity', 'toCity', 'Comapny', 'Driver', 'created_by'
    ).all().order_by('-created_at')
    
    # Filter form
    filter_form = TruckWayBillFilterForm(request.GET)
    
    # Apply filters
    if filter_form.is_valid():
        if filter_form.cleaned_data.get('category'):
            waybills = waybills.filter(Category__icontains=filter_form.cleaned_data['category'])
        if filter_form.cleaned_data.get('goods_type'):
            waybills = waybills.filter(GoodsType__icontains=filter_form.cleaned_data['goods_type'])
        if filter_form.cleaned_data.get('from_city'):
            waybills = waybills.filter(fromCity=filter_form.cleaned_data['from_city'])
        if filter_form.cleaned_data.get('to_city'):
            waybills = waybills.filter(toCity=filter_form.cleaned_data['to_city'])
        if filter_form.cleaned_data.get('company'):
            waybills = waybills.filter(Comapny=filter_form.cleaned_data['company'])
        if filter_form.cleaned_data.get('driver'):
            waybills = waybills.filter(Driver=filter_form.cleaned_data['driver'])
        if filter_form.cleaned_data.get('date_from'):
            waybills = waybills.filter(created_at__date__gte=filter_form.cleaned_data['date_from'])
        if filter_form.cleaned_data.get('date_to'):
            waybills = waybills.filter(created_at__date__lte=filter_form.cleaned_data['date_to'])
        if filter_form.cleaned_data.get('min_cost'):
            waybills = waybills.filter(Cost__gte=filter_form.cleaned_data['min_cost'])
        if filter_form.cleaned_data.get('max_cost'):
            waybills = waybills.filter(Cost__lte=filter_form.cleaned_data['max_cost'])
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        waybills = waybills.filter(
            Q(Category__icontains=search_query) |
            Q(GoodsType__icontains=search_query) |
            Q(fromCity__name__icontains=search_query) |
            Q(toCity__name__icontains=search_query) |
            Q(Comapny__name__icontains=search_query) |
            Q(Driver__fullname__icontains=search_query) |
            Q(Nots__icontains=search_query)
        )
    
    # Get statistics
    total_waybills = waybills.count()
    total_cost = waybills.aggregate(Sum('Cost'))['Cost__sum'] or 0
    avg_cost = waybills.aggregate(Avg('Cost'))['Cost__avg'] or 0
    total_distance = waybills.aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
    
    # Get recent activity (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_waybills = waybills.filter(created_at__gte=thirty_days_ago).count()
    
    # Pagination
    paginator = Paginator(waybills, 15)  # Show 15 waybills per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'filter_form': filter_form,
        'total_waybills': total_waybills,
        'total_cost': total_cost,
        'avg_cost': avg_cost,
        'total_distance': total_distance,
        'recent_waybills': recent_waybills,
        'is_filtered': any(filter_form.cleaned_data.values()) if filter_form.is_valid() else False,
    }
    return render(request, 'waybills/waybill_list.html', context)

@login_required(login_url='app:admin_login')
def waybill_detail(request, pk):
    """View to show waybill details"""
    waybill = get_object_or_404(
        TruckWayBill.objects.select_related(
            'fromCity', 'toCity', 'Comapny', 'Driver', 'created_by'
        ),
        pk=pk
    )
    
    context = {
        'waybill': waybill,
    }
    return render(request, 'waybills/waybill_detail.html', context)

@login_required(login_url='app:admin_login')
def waybill_create(request):
    """View to create a new waybill"""
    if request.method == 'POST':
        form = TruckWayBillForm(request.POST, user=request.user)
        if form.is_valid():
            waybill = form.save()
            messages.success(request, f'Waybill #{waybill.id} created successfully.')
            return redirect('app:waybill_detail', pk=waybill.pk)
    else:
        form = TruckWayBillForm(user=request.user)
    
    # Get statistics for the form page
    total_cities = City.objects.count()
    total_companies = Company.objects.count()
    total_drivers = Driver.objects.count()
    
    # Get all cities for the template
    all_cities = City.objects.all().order_by('name')
    
    context = {
        'form': form,
        'title': 'Create New Waybill',
        'total_cities': total_cities,
        'total_companies': total_companies,
        'total_drivers': total_drivers,
        'all_cities': all_cities,  # Pass all cities to template
    }
    return render(request, 'waybills/waybill_form.html', context)
@login_required(login_url='app:admin_login')
def waybill_update(request, pk):
    """View to update an existing waybill"""
    waybill = get_object_or_404(TruckWayBill, pk=pk)
    
    if request.method == 'POST':
        form = TruckWayBillForm(request.POST, instance=waybill, user=request.user)
        if form.is_valid():
            waybill = form.save()
            messages.success(request, f'Waybill #{waybill.id} updated successfully.')
            return redirect('app:waybill_detail', pk=waybill.pk)
    else:
        form = TruckWayBillForm(instance=waybill, user=request.user)
    
    context = {
        'form': form,
        'title': f'Edit Waybill #{waybill.id}',
        'waybill': waybill,
    }
    return render(request, 'waybills/waybill_form.html', context)

@login_required
def waybill_delete(request, pk):
    """View to delete a waybill"""
    waybill = get_object_or_404(TruckWayBill, pk=pk)
    
    if request.method == 'POST':
        waybill_id = waybill.id
        waybill.delete()
        messages.success(request, f'Waybill #{waybill_id} deleted successfully.')
        return redirect('app:waybill_list')
    
    context = {
        'waybill': waybill,
    }
    return render(request, 'waybills/waybill_confirm_delete.html', context)

@login_required
def waybill_statistics(request):
    """View to show waybill statistics"""
    # Overall statistics
    total_waybills = TruckWayBill.objects.count()
    total_cost = TruckWayBill.objects.aggregate(Sum('Cost'))['Cost__sum'] or 0
    avg_cost = TruckWayBill.objects.aggregate(Avg('Cost'))['Cost__avg'] or 0
    total_distance = TruckWayBill.objects.aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
    
    # Statistics by company
    company_stats = TruckWayBill.objects.values(
        'Comapny__name'
    ).annotate(
        count=Count('id'),
        total_cost=Sum('Cost'),
        avg_cost=Avg('Cost'),
        total_distance=Sum('DistanceKM')
    ).order_by('-count')[:10]
    
    # Statistics by driver
    driver_stats = TruckWayBill.objects.values(
        'Driver__fullname'
    ).annotate(
        count=Count('id'),
        total_cost=Sum('Cost'),
        avg_cost=Avg('Cost')
    ).order_by('-count')[:10]
    
    # Statistics by city
    from_city_stats = TruckWayBill.objects.values(
        'fromCity__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    to_city_stats = TruckWayBill.objects.values(
        'toCity__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Monthly statistics
    current_year = timezone.now().year
    monthly_stats = []
    for month in range(1, 13):
        month_count = TruckWayBill.objects.filter(
            created_at__year=current_year,
            created_at__month=month
        ).count()
        month_cost = TruckWayBill.objects.filter(
            created_at__year=current_year,
            created_at__month=month
        ).aggregate(Sum('Cost'))['Cost__sum'] or 0
        monthly_stats.append({
            'month': month,
            'count': month_count,
            'cost': month_cost
        })
    
    context = {
        'total_waybills': total_waybills,
        'total_cost': total_cost,
        'avg_cost': avg_cost,
        'total_distance': total_distance,
        'company_stats': company_stats,
        'driver_stats': driver_stats,
        'from_city_stats': from_city_stats,
        'to_city_stats': to_city_stats,
        'monthly_stats': monthly_stats,
        'current_year': current_year,
    }
    return render(request, 'waybills/waybill_statistics.html', context)

from django.http import HttpResponse
from django.template.loader import get_template
from django.template.loader import render_to_string
from xhtml2pdf import pisa
from django.conf import settings
from django.contrib.staticfiles import finders
import os
from io import BytesIO


@login_required
def waybill_print_preview(request, pk):
    """View for print preview with same style as PDF"""
    waybill = get_object_or_404(
        TruckWayBill.objects.select_related(
            'fromCity', 'toCity', 'Comapny', 'Driver', 'created_by'
        ),
        pk=pk
    )
    
    context = {
        'waybill': waybill,
    }
    return render(request, 'waybills/waybill_print_preview.html', context)


@login_required
def waybill_print_preview2(request, pk):
    """View for print preview with same style as PDF"""
    waybill = get_object_or_404(
        TruckWayBill.objects.select_related(
            'fromCity', 'toCity', 'Comapny', 'Driver', 'created_by'
        ),
        pk=pk
    )
    
    context = {
        'waybill': waybill,
    }
    return render(request, 'waybills/waybill_print_preview2.html', context)


@login_required
def waybill_print_preview3(request, pk):
    """View for print preview with same style as PDF"""
    waybill = get_object_or_404(
        TruckWayBill.objects.select_related(
            'fromCity', 'toCity', 'Comapny', 'Driver', 'created_by'
        ),
        pk=pk
    )
    
    context = {
        'waybill': waybill,
    }
    return render(request, 'waybills/waybill_print_preview3.html', context)


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Avg, Count
from django.utils import timezone
from datetime import timedelta
from .models import TruckWayBillOut, City, Company
from .forms import TruckWayBillOutForm, TruckWayBillOutFilterForm



@login_required
def waybill_out_create(request):
    """إنشاء تذكرة شحن صادرة جديدة"""
    if request.method == 'POST':
        form = TruckWayBillOutForm(request.POST, user=request.user)
        if form.is_valid():
            waybill = form.save()
            messages.success(request, f'✅ تم إنشاء التذكرة الصادرة #{waybill.id} بنجاح.')
            return redirect('app:waybill_out_detail', pk=waybill.pk)
    else:
        form = TruckWayBillOutForm(user=request.user)
    
    # الحصول على جميع المدن والشركات للإحصائيات
    all_cities = City.objects.all().order_by('name')
    total_cities = all_cities.count()
    total_companies = Company.objects.count()
    
    # حساب عدد المدن التي لديها إحداثيات
    cities_with_coords = all_cities.exclude(latitude__isnull=True).exclude(longitude__isnull=True).count()
    
    context = {
        'form': form,
        'title': 'إنشاء تذكرة شحن صادرة جديدة',
        'all_cities': all_cities,
        'total_cities': total_cities,
        'total_companies': total_companies,
        'cities_with_coords': cities_with_coords,
    }
    return render(request, 'waybills_out/waybill_out_form.html', context)

@login_required
def waybill_out_detail(request, pk):
    """عرض تفاصيل تذكرة الشحن الصادرة"""
    waybill = get_object_or_404(TruckWayBillOut, pk=pk)
    context = {
        'waybill': waybill,
        'title': f'تفاصيل التذكرة #{waybill.id}',
    }
    return render(request, 'waybills_out/waybill_out_detail.html', context)

@login_required
def waybill_out_list(request):
    """عرض قائمة تذاكر الشحن الصادرة"""
    waybills = TruckWayBillOut.objects.all().order_by('-created_at')
    
    # إحصائيات
    total_waybills = waybills.count()
    total_cost = sum(w.Cost for w in waybills)
    total_distance = sum(w.DistanceKM for w in waybills)
    avg_cost = total_cost / total_waybills if total_waybills > 0 else 0
    
    # آخر 30 يوم
    from django.utils import timezone
    from datetime import timedelta
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_waybills = waybills.filter(created_at__gte=thirty_days_ago).count()
    
    context = {
        'waybills': waybills,
        'total_waybills': total_waybills,
        'total_cost': total_cost,
        'total_distance': total_distance,
        'avg_cost': avg_cost,
        'recent_waybills': recent_waybills,
        'title': 'قائمة تذاكر الشحن الصادرة',
    }
    return render(request, 'waybills_out/waybill_out_list.html', context)

@login_required
def waybill_out_update(request, pk):
    """View to update an existing out waybill"""
    waybill = get_object_or_404(TruckWayBillOut, pk=pk)
    
    if request.method == 'POST':
        form = TruckWayBillOutForm(request.POST, instance=waybill, user=request.user)
        if form.is_valid():
            waybill = form.save()
            messages.success(request, f'Out Waybill #{waybill.id} updated successfully.')
            return redirect('app:waybill_out_detail', pk=waybill.pk)
    else:
        form = TruckWayBillOutForm(instance=waybill, user=request.user)
    
    context = {
        'form': form,
        'title': f'Edit Out Waybill #{waybill.id}',
        'waybill': waybill,
    }
    return render(request, 'waybills_out/waybill_out_form.html', context)


@login_required
def waybill_out_delete(request, pk):
    """View to delete an out waybill"""
    waybill = get_object_or_404(TruckWayBillOut, pk=pk)
    
    if request.method == 'POST':
        waybill_id = waybill.id
        waybill.delete()
        messages.success(request, f'Out Waybill #{waybill_id} deleted successfully.')
        return redirect('app:waybill_out_list')
    
    context = {
        'waybill': waybill,
    }
    return render(request, 'waybills_out/waybill_out_confirm_delete.html', context)


@login_required
def waybill_out_statistics(request):
    """View to show out waybill statistics"""
    # Overall statistics
    total_waybills = TruckWayBillOut.objects.count()
    total_cost = TruckWayBillOut.objects.aggregate(Sum('Cost'))['Cost__sum'] or 0
    avg_cost = TruckWayBillOut.objects.aggregate(Avg('Cost'))['Cost__avg'] or 0
    total_distance = TruckWayBillOut.objects.aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
    
    # Statistics by company
    company_stats = TruckWayBillOut.objects.values(
        'Comapny__name'
    ).annotate(
        count=Count('id'),
        total_cost=Sum('Cost'),
        avg_cost=Avg('Cost'),
        total_distance=Sum('DistanceKM')
    ).order_by('-count')[:10]
    
    # Statistics by driver
    driver_stats = TruckWayBillOut.objects.values(
        'fullnameDriver', 'idNumberDriver'
    ).annotate(
        count=Count('id'),
        total_cost=Sum('Cost'),
        avg_cost=Avg('Cost')
    ).order_by('-count')[:10]
    
    # Statistics by city
    from_city_stats = TruckWayBillOut.objects.values(
        'fromCity__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    to_city_stats = TruckWayBillOut.objects.values(
        'toCity__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Monthly statistics
    current_year = timezone.now().year
    monthly_stats = []
    for month in range(1, 13):
        month_count = TruckWayBillOut.objects.filter(
            created_at__year=current_year,
            created_at__month=month
        ).count()
        month_cost = TruckWayBillOut.objects.filter(
            created_at__year=current_year,
            created_at__month=month
        ).aggregate(Sum('Cost'))['Cost__sum'] or 0
        monthly_stats.append({
            'month': month,
            'count': month_count,
            'cost': month_cost
        })
    
    context = {
        'total_waybills': total_waybills,
        'total_cost': total_cost,
        'avg_cost': avg_cost,
        'total_distance': total_distance,
        'company_stats': company_stats,
        'driver_stats': driver_stats,
        'from_city_stats': from_city_stats,
        'to_city_stats': to_city_stats,
        'monthly_stats': monthly_stats,
        'current_year': current_year,
    }
    return render(request, 'waybills_out/waybill_out_statistics.html', context)



@login_required
def waybill_out_print_preview(request, pk):
    """View for print preview of out waybill"""
    waybill = get_object_or_404(
        TruckWayBillOut.objects.select_related(
            'fromCity', 'toCity', 'Comapny', 'created_by'
        ),
        pk=pk
    )
    
    context = {
        'waybill': waybill,
    }
    return render(request, 'waybills_out/waybill_out_print_preview.html', context)


@login_required
def about_edit(request):
    """
    Single page to edit About settings
    If no record exists, creates one automatically
    """
    # Get the first About record or create a new one if none exists
    about1 = about.objects.first()
    
    if not about1:
        # Create default settings if none exist
        about1 = about.objects.create(priceforKM=1.0, Percent=10.0)
        messages.info(request, 'Default settings created. Please update them as needed.')
    
    if request.method == 'POST':
        form = AboutForm(request.POST, instance=about1)
        if form.is_valid():
            form.save()
            messages.success(request, 'Settings updated successfully!')
            return redirect('app:about_edit')
        else:
            # إذا كان الفورم غير صالح، نعرض الأخطاء
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = AboutForm(instance=about1)
    
    context = {
        'form': form,
        'about': about1,
        'title': 'Edit About Settings'
    }
    return render(request, 'about/about_edit.html', context)


# User List View (Admin only)
@login_required
@staff_member_required
def user_list(request):
    """View to list all users (admin only)"""
    users = User.objects.all().order_by('-date_joined')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    # Filter by admin status
    admin_filter = request.GET.get('admin')
    if admin_filter == 'yes':
        users = users.filter(is_admin=True)
    elif admin_filter == 'no':
        users = users.filter(is_admin=False)
    
    # Filter by active status
    active_filter = request.GET.get('active')
    if active_filter == 'yes':
        users = users.filter(is_active=True)
    elif active_filter == 'no':
        users = users.filter(is_active=False)
    
    # Get statistics
    total_users = users.count()
    total_admins = User.objects.filter(is_admin=True).count()
    total_active = User.objects.filter(is_active=True).count()
    
    # Pagination
    paginator = Paginator(users, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'admin_filter': admin_filter,
        'active_filter': active_filter,
        'total_users': total_users,
        'total_admins': total_admins,
        'total_active': total_active,
    }
    return render(request, 'users/user_list.html', context)


# User Detail View
@login_required
def user_detail(request, pk):
    """View to show user details"""
    user = get_object_or_404(User, pk=pk)
    
    # Check permissions - users can view their own profile, admins can view any
    if request.user != user and not request.user.is_admin:
        messages.error(request, "You don't have permission to view this user.")
        return redirect('app:user_list')
    
    # Get user statistics
    waybills_created = TruckWayBill.objects.filter(created_by=user).count()
    waybills_out_created = TruckWayBillOut.objects.filter(created_by=user).count()
    total_waybills = waybills_created + waybills_out_created
    
    # Get recent activity
    recent_waybills = TruckWayBill.objects.filter(created_by=user).order_by('-created_at')[:5]
    recent_waybills_out = TruckWayBillOut.objects.filter(created_by=user).order_by('-created_at')[:5]
    
    context = {
        'viewed_user': user,
        'waybills_created': waybills_created,
        'waybills_out_created': waybills_out_created,
        'total_waybills': total_waybills,
        'recent_waybills': recent_waybills,
        'recent_waybills_out': recent_waybills_out,
    }
    return render(request, 'users/user_detail.html', context)


# User Create View (Admin only)
@login_required
@staff_member_required
def user_create(request):
    """View to create a new user (admin only)"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User "{user.username}" created successfully.')
            return redirect('app:user_detail', pk=user.pk)
    else:
        form = CustomUserCreationForm()
    
    context = {
        'form': form,
        'title': 'Create New User'
    }
    return render(request, 'users/user_form.html', context)


# User Update View
@login_required
def user_update(request, pk):
    """View to update user information"""
    user = get_object_or_404(User, pk=pk)
    
    # Check permissions
    if request.user != user and not request.user.is_admin:
        messages.error(request, "You don't have permission to edit this user.")
        return redirect('app:user_list')
    
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User "{user.username}" updated successfully.')
            return redirect('app:user_detail', pk=user.pk)
    else:
        form = CustomUserChangeForm(instance=user)
    
    context = {
        'form': form,
        'title': f'Edit User: {user.username}',
        'edit_user': user
    }
    return render(request, 'users/user_form.html', context)


# User Delete View (Admin only)
@login_required
@staff_member_required
def user_delete(request, pk):
    """View to delete a user (admin only)"""
    user = get_object_or_404(User, pk=pk)
    
    # Prevent deleting yourself
    if request.user == user:
        messages.error(request, "You cannot delete your own account.")
        return redirect('app:user_list')
    
    # Check if user has associated records
    waybills_count = TruckWayBill.objects.filter(created_by=user).count()
    waybills_out_count = TruckWayBillOut.objects.filter(created_by=user).count()
    total_waybills = waybills_count + waybills_out_count
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User "{username}" deleted successfully.')
        return redirect('app:user_list')
    
    context = {
        'delete_user': user,
        'waybills_count': waybills_count,
        'waybills_out_count': waybills_out_count,
        'total_waybills': total_waybills,
    }
    return render(request, 'users/user_confirm_delete.html', context)


# User Profile View (Self)
@login_required
def user_profile(request):
    """View for users to see and edit their own profile"""
    user = request.user
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('app:user_profile')
    else:
        form = UserProfileForm(instance=user)
    
    # Get user statistics
    waybills_created = TruckWayBill.objects.filter(created_by=user).count()
    waybills_out_created = TruckWayBillOut.objects.filter(created_by=user).count()
    total_waybills = waybills_created + waybills_out_created
    
    context = {
        'form': form,
        'waybills_created': waybills_created,
        'waybills_out_created': waybills_out_created,
        'total_waybills': total_waybills,
    }
    return render(request, 'users/user_profile.html', context)


# Change Password View
@login_required
def user_change_password(request):
    """View for users to change their password"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep user logged in
            messages.success(request, 'Your password was successfully updated!')
            return redirect('app:user_profile')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    
    context = {
        'form': form
    }
    return render(request, 'users/change_password.html', context)


# Toggle User Status (Admin only)
@login_required
@staff_member_required
def user_toggle_active(request, pk):
    """Toggle user active status (admin only)"""
    user = get_object_or_404(User, pk=pk)
    
    # Prevent deactivating yourself
    if request.user == user:
        messages.error(request, "You cannot change your own status.")
        return redirect('app:user_list')
    
    user.is_active = not user.is_active
    user.save()
    
    status = "activated" if user.is_active else "deactivated"
    messages.success(request, f'User "{user.username}" has been {status}.')
    return redirect('app:user_detail', pk=user.pk)


# Toggle Admin Status (Admin only)
@login_required
@staff_member_required
def user_toggle_admin(request, pk):
    """Toggle user admin status (admin only)"""
    user = get_object_or_404(User, pk=pk)
    
    # Prevent removing admin from yourself
    if request.user == user:
        messages.error(request, "You cannot change your own admin status.")
        return redirect('app:user_list')
    
    user.is_admin = not user.is_admin
    user.is_staff = user.is_admin  # Keep is_staff in sync with is_admin
    user.save()
    
    status = "granted admin privileges" if user.is_admin else "removed admin privileges"
    messages.success(request, f'User "{user.username}" has been {status}.')
    return redirect('app:user_detail', pk=user.pk)


@login_required
def equipmenttype_list(request):
    """View to list all equipment types"""
    equipmenttypes = Equipmenttype.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        equipmenttypes = equipmenttypes.filter(
            Q(name__icontains=search_query) | 
            Q(Unite__icontains=search_query)
        )
    
    # Get statistics
    total_count = equipmenttypes.count()
    time_count = equipmenttypes.filter(Counttype='Time').count()
    distance_count = equipmenttypes.filter(Counttype='distance').count()
    
    # Get usage statistics for each equipment type
    # (You can add related models here if needed)
    for eq in equipmenttypes:
        # Example: Count how many times this equipment type is used
        # eq.usage_count = RelatedModel.objects.filter(equipment_type=eq).count()
        eq.usage_count = 0  # Placeholder, replace with actual related model count
    
    # Pagination
    paginator = Paginator(equipmenttypes, 10)  # Show 10 items per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_count': total_count,
        'time_count': time_count,
        'distance_count': distance_count,
    }
    return render(request, 'equipmenttypes/equipmenttype_list.html', context)

@login_required
def equipmenttype_detail(request, pk):
    """View to show equipment type details"""
    equipmenttype = get_object_or_404(Equipmenttype, pk=pk)
    
    # Get related items (add your related models here)
    # related_items = RelatedModel.objects.filter(equipment_type=equipmenttype)
    
    context = {
        'equipmenttype': equipmenttype,
        # 'related_items': related_items,
        # 'related_count': related_items.count(),
    }
    return render(request, 'equipmenttypes/equipmenttype_detail.html', context)

@login_required
def equipmenttype_create(request):
    """View to create a new equipment type"""
    if request.method == 'POST':
        form = EquipmenttypeForm(request.POST)
        if form.is_valid():
            equipmenttype = form.save()
            messages.success(request, f'تم إضافة نوع قطع الغيار "{equipmenttype.name}" بنجاح.')
            return redirect('app:equipmenttype_detail', pk=equipmenttype.pk)
    else:
        form = EquipmenttypeForm()
    
    # Get count type choices for display
    count_type_choices = Equipmenttype.STATUS
    
    context = {
        'form': form,
        'title': 'إضافة نوع قطع الغيار جديد',
        'button_text': 'إضافة',
        'count_type_choices': count_type_choices,
    }
    return render(request, 'equipmenttypes/equipmenttype_form.html', context)

@login_required
def equipmenttype_update(request, pk):
    """View to update an existing equipment type"""
    equipmenttype = get_object_or_404(Equipmenttype, pk=pk)
    
    if request.method == 'POST':
        form = EquipmenttypeForm(request.POST, instance=equipmenttype)
        if form.is_valid():
            equipmenttype = form.save()
            messages.success(request, f'تم تحديث نوع قطع الغيار "{equipmenttype.name}" بنجاح.')
            return redirect('app:equipmenttype_detail', pk=equipmenttype.pk)
    else:
        form = EquipmenttypeForm(instance=equipmenttype)
    
    # Get count type choices for display
    count_type_choices = Equipmenttype.STATUS
    
    context = {
        'form': form,
        'title': f'تعديل نوع قطع الغيار: {equipmenttype.name}',
        'button_text': 'تحديث',
        'equipmenttype': equipmenttype,
        'count_type_choices': count_type_choices,
    }
    return render(request, 'equipmenttypes/equipmenttype_form.html', context)

@login_required
def equipmenttype_delete(request, pk):
    """View to delete an equipment type"""
    equipmenttype = get_object_or_404(Equipmenttype, pk=pk)
    
    # Check if equipment type is used in any related models
    # usage_count = RelatedModel.objects.filter(equipment_type=equipmenttype).count()
    usage_count = 0  # Placeholder, replace with actual related model count
    
    if request.method == 'POST':
        equipmenttype_name = equipmenttype.name
        equipmenttype.delete()
        messages.success(request, f'تم حذف نوع قطع الغيار "{equipmenttype_name}" بنجاح.')
        return redirect('app:equipmenttype_list')
    
    context = {
        'equipmenttype': equipmenttype,
        'usage_count': usage_count,
        'has_related': usage_count > 0,
    }
    return render(request, 'equipmenttypes/equipmenttype_confirm_delete.html', context)


@login_required
def equipment_list(request):
    """عرض قائمة جميع قطع الغيار"""
    equipment_list = Equipment.objects.select_related('type').all()
    
    # وظيفة البحث
    search_query = request.GET.get('search', '')
    if search_query:
        equipment_list = equipment_list.filter(
            Q(name__icontains=search_query) | 
            Q(model__icontains=search_query) |
            Q(type__name__icontains=search_query)
        )
    
    # تصفية حسب نوع المعدة
    type_filter = request.GET.get('type', '')
    if type_filter:
        equipment_list = equipment_list.filter(type_id=type_filter)
    
    # الإحصائيات
    total_count = equipment_list.count()
    
    # الحصول على جميع أنواع المعدات للفلتر
    equipment_types = Equipmenttype.objects.all()
    
    # الترقيم
    paginator = Paginator(equipment_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # إضافة حالة التنبيه لكل معدة
    for equipment in page_obj:
        if equipment.CounttoNotif > 0:
            # يمكنك إضافة منطق التنبيه هنا
            equipment.needs_notification = False  # مثال
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'type_filter': type_filter,
        'total_count': total_count,
        'equipment_types': equipment_types,
    }
    return render(request, 'equipments/equipment_list.html', context)

@login_required
def equipment_detail(request, pk):
    """عرض تفاصيل قطع الغيار"""
    equipment = get_object_or_404(Equipment.objects.select_related('type'), pk=pk)
    
    # يمكنك إضافة إحصائيات إضافية هنا
    # مثلاً: عدد مرات استخدام المعدة في التذاكر
    
    context = {
        'equipment': equipment,
    }
    return render(request, 'equipments/equipment_detail.html', context)

@login_required
def equipment_create(request):
    """إضافة قطع الغيار جديدة"""
    if request.method == 'POST':
        form = EquipmentForm(request.POST)
        if form.is_valid():
            equipment = form.save()
            messages.success(request, f'تم إضافة قطع الغيار "{equipment.name}" بنجاح.')
            return redirect('app:equipment_detail', pk=equipment.pk)
    else:
        form = EquipmentForm()
    
    # الحصول على جميع أنواع المعدات لعرضها في القائمة المنسدلة
    equipment_types = Equipmenttype.objects.all()
    
    context = {
        'form': form,
        'title': 'إضافة قطع الغيار جديدة',
        'button_text': 'إضافة',
        'equipment_types': equipment_types,
    }
    return render(request, 'equipments/equipment_form.html', context)

@login_required
def equipment_update(request, pk):
    """تعديل بيانات قطع الغيار"""
    equipment = get_object_or_404(Equipment, pk=pk)
    
    if request.method == 'POST':
        form = EquipmentForm(request.POST, instance=equipment)
        if form.is_valid():
            equipment = form.save()
            messages.success(request, f'تم تحديث بيانات قطع الغيار "{equipment.name}" بنجاح.')
            return redirect('app:equipment_detail', pk=equipment.pk)
    else:
        form = EquipmentForm(instance=equipment)
    
    # الحصول على جميع أنواع المعدات لعرضها في القائمة المنسدلة
    equipment_types = Equipmenttype.objects.all()
    
    context = {
        'form': form,
        'title': f'تعديل قطع الغيار: {equipment.name}',
        'button_text': 'تحديث',
        'equipment': equipment,
        'equipment_types': equipment_types,
    }
    return render(request, 'equipments/equipment_form.html', context)

@login_required
def equipment_delete(request, pk):
    """حذف قطع الغيار"""
    equipment = get_object_or_404(Equipment, pk=pk)
    
    # التحقق من استخدام المعدة في أي مكان آخر
    # usage_count = RelatedModel.objects.filter(equipment=equipment).count()
    usage_count = 0  # استبدل هذا بالفحص الفعلي
    
    if request.method == 'POST':
        equipment_name = equipment.name
        equipment.delete()
        messages.success(request, f'تم حذف قطع الغيار "{equipment_name}" بنجاح.')
        return redirect('app:equipment_list')
    
    context = {
        'equipment': equipment,
        'usage_count': usage_count,
        'has_related': usage_count > 0,
    }
    return render(request, 'equipments/equipment_confirm_delete.html', context)


@login_required
def partcar_list(request):
    """عرض قائمة جميع قطع السيارات"""
    partcars = partCar.objects.all().order_by('name')
    
    # وظيفة البحث
    search_query = request.GET.get('search', '')
    if search_query:
        partcars = partcars.filter(
            Q(name__icontains=search_query)
        )
    
    # الإحصائيات
    total_count = partcars.count()
    
    # الحصول على إحصائيات الاستخدام (إذا كان هناك نموذج يرتبط به)
    # يمكنك تعديل هذا حسب النماذج المرتبطة في مشروعك
    for part in partcars:
        # مثال: عدد مرات استخدام القطعة في طلبات الصيانة
        # part.usage_count = MaintenanceRequest.objects.filter(part=part).count()
        part.usage_count = 0  # قيمة افتراضية
    
    # الترقيم
    paginator = Paginator(partcars, 15)  # 15 عنصر في كل صفحة
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # إحصائيات للبطاقات العلوية
    used_parts = sum(1 for part in partcars if part.usage_count > 0)
    unused_parts = total_count - used_parts
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_count': total_count,
        'used_parts': used_parts,
        'unused_parts': unused_parts,
    }
    return render(request, 'partcars/partcar_list.html', context)

@login_required
def partcar_detail(request, pk):
    """عرض تفاصيل القطعة"""
    partcar = get_object_or_404(partCar, pk=pk)
    
    # الحصول على العناصر المرتبطة (عدل حسب نماذج مشروعك)
    # related_items = MaintenanceRequest.objects.filter(part=partcar)
    related_items = []
    related_count = len(related_items)
    
    # إحصائيات إضافية
    created_date = getattr(partcar, 'created_at', None)
    updated_date = getattr(partcar, 'updated_at', None)
    
    context = {
        'partcar': partcar,
        'related_items': related_items,
        'related_count': related_count,
        'created_date': created_date,
        'updated_date': updated_date,
    }
    return render(request, 'partcars/partcar_detail.html', context)

@login_required
def partcar_create(request):
    """إضافة قطعة جديدة"""
    if request.method == 'POST':
        form = PartCarForm(request.POST)
        if form.is_valid():
            partcar = form.save()
            messages.success(request, f'✅ تم إضافة القطعة "{partcar.name}" بنجاح.')
            return redirect('app:partcar_detail', pk=partcar.pk)
    else:
        form = PartCarForm()
    
    # جلب آخر 5 قطع مضافة لعرضها في الصفحة
    recent_parts = partCar.objects.all().order_by('-id')[:5]
    
    context = {
        'form': form,
        'title': 'إضافة قطعة جديدة',
        'button_text': 'إضافة',
        'recent_parts': recent_parts,
    }
    return render(request, 'partcars/partcar_form.html', context)

@login_required
def partcar_update(request, pk):
    """تعديل بيانات القطعة"""
    partcar = get_object_or_404(partCar, pk=pk)
    
    if request.method == 'POST':
        form = PartCarForm(request.POST, instance=partcar)
        if form.is_valid():
            partcar = form.save()
            messages.success(request, f'✅ تم تحديث بيانات القطعة "{partcar.name}" بنجاح.')
            return redirect('app:partcar_detail', pk=partcar.pk)
    else:
        form = PartCarForm(instance=partcar)
    
    context = {
        'form': form,
        'title': f'تعديل القطعة: {partcar.name}',
        'button_text': 'تحديث',
        'partcar': partcar,
    }
    return render(request, 'partcars/partcar_form.html', context)

@login_required
def partcar_delete(request, pk):
    """حذف القطعة"""
    partcar = get_object_or_404(partCar, pk=pk)
    
    # التحقق من استخدام القطعة في أي مكان آخر
    # usage_count = MaintenanceRequest.objects.filter(part=partcar).count()
    usage_count = 0  # استبدل هذا بالفحص الفعلي حسب نماذج مشروعك
    
    if request.method == 'POST':
        partcar_name = partcar.name
        partcar.delete()
        messages.success(request, f'✅ تم حذف القطعة "{partcar_name}" بنجاح.')
        return redirect('app:partcar_list')
    
    context = {
        'partcar': partcar,
        'usage_count': usage_count,
        'has_related': usage_count > 0,
    }
    return render(request, 'partcars/partcar_confirm_delete.html', context)

@login_required
def partcar_bulk_delete(request):
    """حذف عدة قطع دفعة واحدة"""
    if request.method == 'POST':
        part_ids = request.POST.getlist('part_ids')
        if part_ids:
            deleted_count = partCar.objects.filter(id__in=part_ids).delete()[0]
            messages.success(request, f'✅ تم حذف {deleted_count} قطعة/قطع بنجاح.')
        else:
            messages.warning(request, '❌ لم يتم تحديد أي قطع للحذف.')
    
    return redirect('app:partcar_list')


@login_required
def maintenance_list(request):
    """عرض قائمة جميع سجلات الصيانة"""
    maintenance_list = Maintenance.objects.select_related(
        'Car', 'Equipment', 'partCar'
    ).all().order_by('-date', '-id')
    
    # وظيفة البحث
    search_query = request.GET.get('search', '')
    if search_query:
        maintenance_list = maintenance_list.filter(
            Q(Car__name__icontains=search_query) |
            Q(Car__plate_number__icontains=search_query) |
            Q(Equipment__name__icontains=search_query) |
            Q(partCar__name__icontains=search_query)
        )
    
    # تصفية حسب التاريخ
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        maintenance_list = maintenance_list.filter(date__gte=date_from)
    if date_to:
        maintenance_list = maintenance_list.filter(date__lte=date_to)
    
    # تصفية حسب السيارة
    car_filter = request.GET.get('car', '')
    if car_filter:
        maintenance_list = maintenance_list.filter(Car_id=car_filter)
    
    # تصفية حسب المعدة
    equipment_filter = request.GET.get('equipment', '')
    if equipment_filter:
        maintenance_list = maintenance_list.filter(Equipment_id=equipment_filter)
    
    # تصفية حسب قطعة الغيار
    part_filter = request.GET.get('part', '')
    if part_filter:
        maintenance_list = maintenance_list.filter(partCar_id=part_filter)
    
    # الإحصائيات
    total_count = maintenance_list.count()
    
    # إحصائيات إضافية
    today = timezone.now().date()
    today_count = maintenance_list.filter(date=today).count()
    this_week_count = maintenance_list.filter(
        date__gte=today - timedelta(days=7)
    ).count()
    this_month_count = maintenance_list.filter(
        date__gte=today - timedelta(days=30)
    ).count()
    
    # الحصول على قوائم للفلترة
    cars = Car.objects.all().order_by('IDCar')
    equipments = Equipment.objects.all().order_by('name')
    parts = partCar.objects.all().order_by('name')
    
    # الترقيم
    paginator = Paginator(maintenance_list, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'date_from': date_from,
        'date_to': date_to,
        'car_filter': car_filter,
        'equipment_filter': equipment_filter,
        'part_filter': part_filter,
        'total_count': total_count,
        'today_count': today_count,
        'this_week_count': this_week_count,
        'this_month_count': this_month_count,
        'cars': cars,
        'equipments': equipments,
        'parts': parts,
    }
    return render(request, 'maintenances/maintenance_list.html', context)

@login_required
def maintenance_detail(request, pk):
    """عرض تفاصيل سجل الصيانة"""
    maintenance = get_object_or_404(
        Maintenance.objects.select_related('Car', 'Equipment', 'partCar'),
        pk=pk
    )
    
    # الحصول على سجلات صيانة أخرى لنفس السيارة
    car_maintenances = Maintenance.objects.filter(
        Car=maintenance.Car
    ).exclude(pk=pk).select_related('Equipment', 'partCar').order_by('-date')[:5]
    
    # الحصول على سجلات صيانة أخرى لنفس قطعة الغيار
    part_maintenances = Maintenance.objects.filter(
        partCar=maintenance.partCar
    ).exclude(pk=pk).select_related('Car', 'Equipment').order_by('-date')[:5]
    
    context = {
        'maintenance': maintenance,
        'car_maintenances': car_maintenances,
        'part_maintenances': part_maintenances,
    }
    return render(request, 'maintenances/maintenance_detail.html', context)

@login_required
def maintenance_create(request):
    """إضافة سجل صيانة جديد"""
    if request.method == 'POST':
        form = MaintenanceForm(request.POST)
        if form.is_valid():
            maintenance = form.save()
            messages.success(request, f'✅ تم إضافة سجل الصيانة قطع الغيار {maintenance.Equipment.name} بنجاح')
            return redirect('app:maintenance_list')
    else:
        form = MaintenanceForm()
    
    # إحصائيات المخزون للعرض
    all_equipments = Equipment.objects.all()
    total_equipment = all_equipments.count()
    available_count = sum(1 for e in all_equipments if e.available_quantity > 0)
    out_of_stock_count = total_equipment - available_count
    
    # البيانات للقوائم المنسدلة
    cars = Car.objects.all().order_by('IDCar')
    
    # المعدات المتاحة فقط
    equipments = []
    for e in all_equipments:
        if e.available_quantity > 0:
            equipments.append(e)
    
    parts = partCar.objects.all().order_by('name')
    
    context = {
        'form': form,
        'title': 'إضافة سجل صيانة جديد',
        'button_text': 'إضافة',
        'cars': cars,
        'equipments': equipments,
        'parts': parts,
        'total_equipment': total_equipment,
        'available_count': available_count,
        'out_of_stock_count': out_of_stock_count,
    }
    return render(request, 'maintenances/maintenance_form.html', context)

@login_required
def maintenance_update(request, pk):
    """تعديل سجل الصيانة"""
    maintenance = get_object_or_404(
        Maintenance.objects.select_related('Car', 'Equipment', 'partCar'), 
        pk=pk
    )
    
    if request.method == 'POST':
        form = MaintenanceForm(request.POST, instance=maintenance)
        if form.is_valid():
            # حفظ التعديلات
            updated_maintenance = form.save()
            
            # رسالة نجاح مع تفاصيل أكثر
            messages.success(
                request, 
                f'✅ تم تحديث سجل الصيانة للسيارة "{updated_maintenance.Car.IDCar}" '
                f'قطع الغيار "{updated_maintenance.Equipment.name}" بنجاح.'
            )
            
            # التوجيه إلى صفحة التفاصيل
            return redirect('app:maintenance_detail', pk=updated_maintenance.pk)
        else:
            # رسالة خطأ إذا كان النموذج غير صالح
            messages.error(request, '❌ حدث خطأ في تحديث سجل الصيانة. يرجى التحقق من البيانات.')
    else:
        form = MaintenanceForm(instance=maintenance)
    
    # إحصائيات إضافية للعرض
    total_maintenances = Maintenance.objects.filter(
        Equipment=maintenance.Equipment
    ).count()
    
    # إحصائيات المخزون
    equipment = maintenance.Equipment
    stock_info = {
        'total_purchased': equipment.total_purchased,
        'total_maintenance': equipment.total_maintenance,
        'available': equipment.available_quantity,
    }
    
    context = {
        'form': form,
        'title': f'تعديل سجل الصيانة: {maintenance.Car.IDCar} - {maintenance.date}',
        'button_text': 'تحديث البيانات',
        'maintenance': maintenance,
        'total_maintenances': total_maintenances,
        'stock_info': stock_info,
        'is_update': True,  # للتمييز في القالب بين الإضافة والتعديل
    }
    return render(request, 'maintenances/maintenance_form.html', context)

@login_required
def maintenance_delete(request, pk):
    """حذف سجل الصيانة"""
    maintenance = get_object_or_404(Maintenance, pk=pk)
    
    if request.method == 'POST':
        car_name = maintenance.Car.IDCar
        maintenance.delete()
        messages.success(request, f'✅ تم حذف سجل الصيانة للسيارة "{car_name}" بنجاح.')
        return redirect('app:maintenance_list')
    
    context = {
        'maintenance': maintenance,
    }
    return render(request, 'maintenances/maintenance_confirm_delete.html', context)

@login_required
def maintenance_by_car(request, car_id):
    """عرض سجلات الصيانة لسيارة محددة"""
    car = get_object_or_404(Car, pk=car_id)
    maintenances = Maintenance.objects.filter(
        Car=car
    ).select_related('Equipment', 'partCar').order_by('-date')
    
    context = {
        'car': car,
        'maintenances': maintenances,
        'total_count': maintenances.count(),
    }
    return render(request, 'maintenances/maintenance_by_car.html', context)

@login_required
def maintenance_by_part(request, part_id):
    """عرض سجلات الصيانة لقطعة غيار محددة"""
    part = get_object_or_404(partCar, pk=part_id)
    maintenances = Maintenance.objects.filter(
        partCar=part
    ).select_related('Car', 'Equipment').order_by('-date')
    
    context = {
        'part': part,
        'maintenances': maintenances,
        'total_count': maintenances.count(),
    }
    return render(request, 'maintenances/maintenance_by_part.html', context)

@login_required
def maintenance_report(request):
    """تقرير الصيانة"""
    # إحصائيات عامة
    total_maintenances = Maintenance.objects.count()
    
    # الصيانة حسب الشهر
    current_year = timezone.now().year
    monthly_stats = []
    for month in range(1, 13):
        count = Maintenance.objects.filter(
            date__year=current_year,
            date__month=month
        ).count()
        monthly_stats.append({
            'month': month,
            'month_name': f'{month:02d}',
            'count': count
        })
    
    # أكثر السيارات صيانة
    top_cars = Maintenance.objects.values(
        'Car__IDCar'
    ).annotate(
        total=Count('id')
    ).order_by('-total')[:10]
    
    # أكثر قطع الغيار استخداماً
    top_parts = Maintenance.objects.values(
        'partCar__name'
    ).annotate(
        total=Count('id')
    ).order_by('-total')[:10]
    
    context = {
        'total_maintenances': total_maintenances,
        'monthly_stats': monthly_stats,
        'top_cars': top_cars,
        'top_parts': top_parts,
        'current_year': current_year,
    }
    return render(request, 'maintenances/maintenance_report.html', context)


@login_required
def shop_list(request):
    """عرض قائمة جميع المتجر"""
    shops = Shop.objects.all().order_by('name')
    
    # وظيفة البحث
    search_query = request.GET.get('search', '')
    if search_query:
        shops = shops.filter(
            Q(name__icontains=search_query) |
            Q(phone_numbers__icontains=search_query)  # البحث في JSONField
        )
    
    # الإحصائيات
    total_count = shops.count()
    
    # إضافة عدد أرقام الهواتف لكل ورشة
    for shop in shops:
        shop.phones_count = len(shop.phone_numbers) if shop.phone_numbers else 0
    
    # إحصائيات إضافية
    shops_with_phones = sum(1 for shop in shops if shop.phones_count > 0)
    multi_phone_shops = sum(1 for shop in shops if shop.phones_count > 1)
    
    # الترقيم
    paginator = Paginator(shops, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_count': total_count,
        'shops_with_phones': shops_with_phones,
        'multi_phone_shops': multi_phone_shops,
    }
    return render(request, 'shops/shop_list.html', context)

@login_required
def shop_detail(request, pk):
    """عرض تفاصيل المتجر"""
    shop = get_object_or_404(Shop, pk=pk)
    
    # تحليل أرقام الهواتف
    phone_numbers = shop.phone_numbers if shop.phone_numbers else []
    
    # إحصائيات إضافية
    total_phones = len(phone_numbers)
    
    context = {
        'shop': shop,
        'phone_numbers': phone_numbers,
        'total_phones': total_phones,
    }
    return render(request, 'shops/shop_detail.html', context)

@login_required
def shop_create(request):
    """إضافة المتجر جديدة"""
    if request.method == 'POST':
        form = ShopForm(request.POST)
        if form.is_valid():
            shop = form.save()
            messages.success(request, f'✅ تم إضافة المتجر "{shop.name}" بنجاح.')
            return redirect('app:shop_detail', pk=shop.pk)
    else:
        form = ShopForm()
    
    # جلب آخر 5 ورش مضافة
    recent_shops = Shop.objects.all().order_by('-id')[:5]
    
    context = {
        'form': form,
        'title': 'إضافة المتجر جديدة',
        'button_text': 'إضافة',
        'recent_shops': recent_shops,
    }
    return render(request, 'shops/shop_form.html', context)

@login_required
def shop_update(request, pk):
    """تعديل بيانات المتجر"""
    shop = get_object_or_404(Shop, pk=pk)
    
    if request.method == 'POST':
        form = ShopForm(request.POST, instance=shop)
        if form.is_valid():
            shop = form.save()
            messages.success(request, f'✅ تم تحديث بيانات المتجر "{shop.name}" بنجاح.')
            return redirect('app:shop_detail', pk=shop.pk)
    else:
        form = ShopForm(instance=shop)
    
    context = {
        'form': form,
        'title': f'تعديل المتجر: {shop.name}',
        'button_text': 'تحديث',
        'shop': shop,
    }
    return render(request, 'shops/shop_form.html', context)

@login_required
def shop_delete(request, pk):
    """حذف المتجر"""
    shop = get_object_or_404(Shop, pk=pk)
    
    # التحقق من استخدام الورشة في أي مكان آخر
    # usage_count = RelatedModel.objects.filter(shop=shop).count()
    usage_count = 0  # استبدل هذا بالفحص الفعلي حسب مشروعك
    
    if request.method == 'POST':
        shop_name = shop.name
        shop.delete()
        messages.success(request, f'✅ تم حذف المتجر "{shop_name}" بنجاح.')
        return redirect('app:shop_list')
    
    context = {
        'shop': shop,
        'usage_count': usage_count,
        'has_related': usage_count > 0,
        'phone_numbers': shop.phone_numbers if shop.phone_numbers else [],
    }
    return render(request, 'shops/shop_confirm_delete.html', context)

@login_required
def shop_bulk_delete(request):
    """حذف عدة المتجر دفعة واحدة"""
    if request.method == 'POST':
        shop_ids = request.POST.getlist('shop_ids')
        if shop_ids:
            deleted_count = Shop.objects.filter(id__in=shop_ids).delete()[0]
            messages.success(request, f'✅ تم حذف {deleted_count} المتجر/المتجر بنجاح.')
        else:
            messages.warning(request, '❌ لم يتم تحديد أي المتجر للحذف.')
    
    return redirect('app:shop_list')

@login_required
def shop_export_phones(request, pk):
    """تصدير أرقام الهواتف كنص"""
    shop = get_object_or_404(Shop, pk=pk)
    
    # إنشاء استجابة نصية
    response = HttpResponse(content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="phones_{shop.name}.txt"'
    
    # كتابة أرقام الهواتف في الملف
    if shop.phone_numbers:
        response.write('\n'.join(shop.phone_numbers))
    
    return response

@login_required
def orderbuy_list(request):
    """عرض قائمة جميع طلبات الشراء"""
    orders = OrderBuy.objects.select_related('shop', 'equipment').all()
    
    # وظيفة البحث
    search_query = request.GET.get('search', '')
    if search_query:
        orders = orders.filter(
            Q(shop__name__icontains=search_query) |
            Q(equipment__name__icontains=search_query) |
            Q(equipment__model__icontains=search_query)
        )
    
    # تصفية حسب الحالة
    state_filter = request.GET.get('state', '')
    if state_filter:
        orders = orders.filter(state=state_filter)
    
    # تصفية حسب التاريخ
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        orders = orders.filter(date__gte=date_from)
    if date_to:
        orders = orders.filter(date__lte=date_to)
    
    # تصفية حسب الورشة
    shop_filter = request.GET.get('shop', '')
    if shop_filter:
        orders = orders.filter(shop_id=shop_filter)
    
    # حساب الإجمالي لكل طلب (السعر × العدد)
    for order in orders:
        order.total = order.price * order.count
    
    # الإحصائيات
    total_count = orders.count()
    total_price_sum = orders.aggregate(Sum('price'))['price__sum'] or 0
    total_count_sum = orders.aggregate(Sum('count'))['count__sum'] or 0
    total_amount = sum(order.total for order in orders)  # مجموع (السعر × العدد)
    avg_price = orders.aggregate(Avg('price'))['price__avg'] or 0
    
    # إحصائيات حسب الحالة
    pending_count = orders.filter(state='Pending').count()
    complete_count = orders.filter(state='Complate').count()
    cancel_count = orders.filter(state='Cancel').count()
    
    # إحصائيات حسب الحالة مع المجموع
    pending_total = sum(o.total for o in orders if o.state == 'Pending')
    complete_total = sum(o.total for o in orders if o.state == 'Complate')
    cancel_total = sum(o.total for o in orders if o.state == 'Cancel')
    
    # الحصول على قوائم للفلترة
    shops = Shop.objects.all().order_by('name')
    
    # الترقيم
    paginator = Paginator(orders, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # إضافة أرقام متسلسلة للصفحة الحالية
    start_index = page_obj.start_index()
    
    context = {
        'page_obj': page_obj,
        'start_index': start_index,
        'search_query': search_query,
        'state_filter': state_filter,
        'date_from': date_from,
        'date_to': date_to,
        'shop_filter': shop_filter,
        'total_count': total_count,
        'total_price_sum': total_price_sum,
        'total_count_sum': total_count_sum,
        'total_amount': total_amount,
        'avg_price': avg_price,
        'pending_count': pending_count,
        'complete_count': complete_count,
        'cancel_count': cancel_count,
        'pending_total': pending_total,
        'complete_total': complete_total,
        'cancel_total': cancel_total,
        'shops': shops,
        'status_choices': OrderBuy.STATUS,
    }
    return render(request, 'orderbuys/orderbuy_list.html', context)

@login_required
def orderbuy_detail(request, pk):
    """عرض تفاصيل طلب الشراء"""
    order = get_object_or_404(OrderBuy.objects.select_related('shop', 'equipment__type'), pk=pk)
    
    # حساب الإجمالي
    order.total = order.price * order.count
    
    # إحصائيات الورشة
    shop_orders = OrderBuy.objects.filter(shop=order.shop).exclude(pk=order.pk).select_related('equipment')[:5]
    shop_total = OrderBuy.objects.filter(shop=order.shop).aggregate(
        total=Sum(models.F('price') * models.F('count'))
    )['total'] or 0
    shop_orders_count = OrderBuy.objects.filter(shop=order.shop).count()
    
    # إحصائيات المعدة
    equipment_orders = OrderBuy.objects.filter(equipment=order.equipment).exclude(pk=order.pk).select_related('shop')[:5]
    equipment_orders_count = OrderBuy.objects.filter(equipment=order.equipment).count()
    equipment_avg_price = OrderBuy.objects.filter(equipment=order.equipment).aggregate(
        avg_price=models.Avg('price')
    )['avg_price'] or 0
    
    context = {
        'order': order,
        'shop_orders': shop_orders,
        'shop_total': shop_total,
        'shop_orders_count': shop_orders_count,
        'equipment_orders': equipment_orders,
        'equipment_orders_count': equipment_orders_count,
        'equipment_avg_price': equipment_avg_price,
    }
    return render(request, 'orderbuys/orderbuy_detail.html', context)
@login_required
def orderbuy_create(request):
    """إضافة طلب شراء جديد"""
    if request.method == 'POST':
        form = OrderBuyForm(request.POST)
        if form.is_valid():
            order = form.save()
            messages.success(
                request, 
                f'✅ تم إضافة طلب الشراء رقم #{order.id} بنجاح.'
            )
            return redirect('app:orderbuy_detail', pk=order.pk)
    else:
        form = OrderBuyForm()
        
        # إذا تم تمرير shop_id في URL
        shop_id = request.GET.get('shop')
        if shop_id:
            try:
                form.fields['shop'].initial = Shop.objects.get(pk=shop_id)
            except Shop.DoesNotExist:
                pass
    
    # جلب آخر 5 طلبات
    recent_orders = OrderBuy.objects.select_related('shop', 'equipment').order_by('-id')[:5]
    
    context = {
        'form': form,
        'title': 'إضافة طلب شراء جديد',
        'button_text': 'إضافة',
        'recent_orders': recent_orders,
    }
    return render(request, 'orderbuys/orderbuy_form.html', context)

@login_required
def orderbuy_update(request, pk):
    """تعديل طلب الشراء"""
    order = get_object_or_404(OrderBuy, pk=pk)
    
    if request.method == 'POST':
        form = OrderBuyForm(request.POST, instance=order)
        if form.is_valid():
            order = form.save()
            messages.success(
                request, 
                f'✅ تم تحديث طلب الشراء رقم #{order.id} بنجاح.'
            )
            return redirect('app:orderbuy_detail', pk=order.pk)
    else:
        form = OrderBuyForm(instance=order)
    
    context = {
        'form': form,
        'title': f'تعديل طلب الشراء #{order.id}',
        'button_text': 'تحديث',
        'order': order,
    }
    return render(request, 'orderbuys/orderbuy_form.html', context)

@login_required
def orderbuy_delete(request, pk):
    """حذف طلب الشراء"""
    order = get_object_or_404(OrderBuy, pk=pk)
    
    if request.method == 'POST':
        order_id = order.id
        order.delete()
        messages.success(request, f'✅ تم حذف طلب الشراء #{order_id} بنجاح.')
        return redirect('app:orderbuy_list')
    
    context = {
        'order': order,
    }
    return render(request, 'orderbuys/orderbuy_confirm_delete.html', context)

@login_required
def orderbuy_by_shop(request, shop_id):
    """عرض طلبات شراء المتجر محددة"""
    shop = get_object_or_404(Shop, pk=shop_id)
    orders = OrderBuy.objects.filter(
        shop=shop
    ).select_related('equipment').order_by('-date')
    
    # إحصائيات
    total_orders = orders.count()
    total_spent = orders.filter(state='Complate').aggregate(Sum('price'))['price__sum'] or 0
    pending_orders = orders.filter(state='Pending').count()
    
    # الترقيم
    paginator = Paginator(orders, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'shop': shop,
        'page_obj': page_obj,
        'total_orders': total_orders,
        'total_spent': total_spent,
        'pending_orders': pending_orders,
    }
    return render(request, 'orderbuys/orderbuy_by_shop.html', context)

@login_required
def orderbuy_report(request):
    """تقرير طلبات الشراء"""
    # إحصائيات عامة
    total_orders = OrderBuy.objects.count()
    total_completed = OrderBuy.objects.filter(state='Complate').count()
    total_pending = OrderBuy.objects.filter(state='Pending').count()
    total_cancelled = OrderBuy.objects.filter(state='Cancel').count()
    
    total_revenue = OrderBuy.objects.filter(state='Complate').aggregate(Sum('price'))['price__sum'] or 0
    
    # إحصائيات حسب الشهر
    current_year = timezone.now().year
    monthly_stats = []
    for month in range(1, 13):
        month_orders = OrderBuy.objects.filter(
            date__year=current_year,
            date__month=month
        )
        monthly_stats.append({
            'month': month,
            'month_name': f'{month:02d}',
            'count': month_orders.count(),
            'total': month_orders.aggregate(Sum('price'))['price__sum'] or 0,
            'completed': month_orders.filter(state='Complate').count(),
        })
    
    # أفضل الورش
    top_shops = OrderBuy.objects.filter(
        state='Complate'
    ).values(
        'shop__name'
    ).annotate(
        total_orders=Count('id'),
        total_spent=Sum('price')
    ).order_by('-total_spent')[:10]
    
    # أفضل المعدات
    top_equipment = OrderBuy.objects.filter(
        state='Complate'
    ).values(
        'equipment__name',
        'equipment__model'
    ).annotate(
        total_orders=Count('id'),
        total_spent=Sum('price')
    ).order_by('-total_orders')[:10]
    
    context = {
        'total_orders': total_orders,
        'total_completed': total_completed,
        'total_pending': total_pending,
        'total_cancelled': total_cancelled,
        'total_revenue': total_revenue,
        'monthly_stats': monthly_stats,
        'top_shops': top_shops,
        'top_equipment': top_equipment,
        'current_year': current_year,
    }
    return render(request, 'orderbuys/orderbuy_report.html', context)

# decorators.py
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

# def company_required(login_url=None):
#     def decorator(view_func):
#         @wraps(view_func)
#         def _wrapped_view(request, *args, **kwargs):
#             if not request.user.is_authenticated:
#                 return redirect(login_url or 'app:company_login')
            
#             # تحقق إضافي
#             if not hasattr(request.user, 'company_profile'):
#                 messages.error(request, 'ليس لديك صلاحية الوصول')
#                 return redirect(login_url or 'app:company_login')
            
#             return view_func(request, *args, **kwargs)
#         return _wrapped_view
#     return decorator
#     # company_views.py - نسخة مصححة

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count, Avg
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Company, TruckWayBill, TruckWayBillOut, City, Driver

def company_required(view_func):
    """Decorator to check if user has a company profile"""
    def wrapper(request, *args, **kwargs):
        try:
            company = Company.objects.get(User=request.user)
            request.company = company
            return view_func(request, *args, **kwargs)
        except Company.DoesNotExist:
            messages.error(request, "ليس لديك صلاحية الوصول إلى هذه الصفحة")
            return redirect('app:company_login')
    return wrapper

@login_required(login_url='app:company_login')
@company_required
def company_dashboard(request):
    """Company dashboard home page"""
    company = request.company
    
    # Get statistics for this company
    total_waybills = TruckWayBill.objects.filter(Comapny=company).count()
    total_waybills_out = TruckWayBillOut.objects.filter(Comapny=company).count()
    
    # Get current month statistics
    current_month = timezone.now().month
    current_year = timezone.now().year
    
    month_waybills = TruckWayBill.objects.filter(
        Comapny=company,
        created_at__month=current_month,
        created_at__year=current_year
    ).count()
    
    month_waybills_out = TruckWayBillOut.objects.filter(
        Comapny=company,
        created_at__month=current_month,
        created_at__year=current_year
    ).count()
    
    # Get cost statistics
    total_cost = TruckWayBill.objects.filter(Comapny=company).aggregate(Sum('Cost'))['Cost__sum'] or 0
    total_cost_out = TruckWayBillOut.objects.filter(Comapny=company).aggregate(Sum('Cost'))['Cost__sum'] or 0
    
    # Get distance statistics
    total_distance = TruckWayBill.objects.filter(Comapny=company).aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
    total_distance_out = TruckWayBillOut.objects.filter(Comapny=company).aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
    
    # Get recent waybills
    recent_waybills = TruckWayBill.objects.filter(
        Comapny=company
    ).select_related('fromCity', 'toCity', 'Driver').order_by('-created_at')[:10]
    
    recent_waybills_out = TruckWayBillOut.objects.filter(
        Comapny=company
    ).select_related('fromCity', 'toCity').order_by('-created_at')[:10]
    
    # Get top destinations
    top_destinations = TruckWayBill.objects.filter(
        Comapny=company
    ).values('toCity__name').annotate(
        count=Count('id'),
        total_cost=Sum('Cost')
    ).order_by('-count')[:5]
    
    # Get monthly trend
    last_6_months = []
    for i in range(5, -1, -1):
        month = current_month - i
        year = current_year
        if month <= 0:
            month += 12
            year -= 1
        
        month_count = TruckWayBill.objects.filter(
            Comapny=company,
            created_at__month=month,
            created_at__year=year
        ).count()
        
        month_out_count = TruckWayBillOut.objects.filter(
            Comapny=company,
            created_at__month=month,
            created_at__year=year
        ).count()
        
        month_name = f"{month:02d}/{year}"
        last_6_months.append({
            'month': month_name,
            'count': month_count,
            'out_count': month_out_count,
            'total': month_count + month_out_count
        })
    
    context = {
        'company': company,
        'total_waybills': total_waybills,
        'total_waybills_out': total_waybills_out,
        'month_waybills': month_waybills,
        'month_waybills_out': month_waybills_out,
        'total_cost': total_cost,
        'total_cost_out': total_cost_out,
        'total_distance': total_distance,
        'total_distance_out': total_distance_out,
        'recent_waybills': recent_waybills,
        'recent_waybills_out': recent_waybills_out,
        'top_destinations': top_destinations,
        'monthly_trend': last_6_months,
    }
    return render(request, 'app/dashboard.html', context)

@login_required
@company_required
def company_waybills(request):
    """View all regular waybills for the company"""
    company = request.company
    waybills = TruckWayBill.objects.filter(
        Comapny=company
    ).select_related('fromCity', 'toCity', 'Driver').order_by('-created_at')
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        waybills = waybills.filter(
            Q(SalesOrder__icontains=search_query) |
            Q(SalesOffice__icontains=search_query) |
            Q(fromCity__name__icontains=search_query) |
            Q(toCity__name__icontains=search_query) |
            Q(Driver__name__icontains=search_query)
        )
    
    # Date filters
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        waybills = waybills.filter(created_at__date__gte=date_from)
    if date_to:
        waybills = waybills.filter(created_at__date__lte=date_to)
    
    # City filters
    from_city = request.GET.get('from_city', '')
    to_city = request.GET.get('to_city', '')
    
    if from_city:
        waybills = waybills.filter(fromCity_id=from_city)
    if to_city:
        waybills = waybills.filter(toCity_id=to_city)
    
    # Statistics
    total_count = waybills.count()
    total_cost = waybills.aggregate(Sum('Cost'))['Cost__sum'] or 0
    avg_cost = waybills.aggregate(Avg('Cost'))['Cost__avg'] or 0
    total_distance = waybills.aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
    
    # Cities for filters
    cities = City.objects.all().order_by('name')
    
    # Pagination
    paginator = Paginator(waybills, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'company': company,
        'page_obj': page_obj,
        'search_query': search_query,
        'date_from': date_from,
        'date_to': date_to,
        'from_city': from_city,
        'to_city': to_city,
        'total_count': total_count,
        'total_cost': total_cost,
        'avg_cost': avg_cost,
        'total_distance': total_distance,
        'cities': cities,
    }
    return render(request, 'app/waybills.html', context)

@login_required
@company_required
def company_waybills_out(request):
    """View all external waybills for the company"""
    company = request.company
    waybills = TruckWayBillOut.objects.filter(
        Comapny=company
    ).select_related('fromCity', 'toCity').order_by('-created_at')
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        waybills = waybills.filter(
            Q(SalesOrder__icontains=search_query) |
            Q(SalesOffice__icontains=search_query) |
            Q(fullnameDriver__icontains=search_query) |
            Q(IDCar__icontains=search_query) |
            Q(fromCity__name__icontains=search_query) |
            Q(toCity__name__icontains=search_query)
        )
    
    # Date filters
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        waybills = waybills.filter(created_at__date__gte=date_from)
    if date_to:
        waybills = waybills.filter(created_at__date__lte=date_to)
    
    # City filters
    from_city = request.GET.get('from_city', '')
    to_city = request.GET.get('to_city', '')
    
    if from_city:
        waybills = waybills.filter(fromCity_id=from_city)
    if to_city:
        waybills = waybills.filter(toCity_id=to_city)
    
    # Statistics
    total_count = waybills.count()
    total_cost = waybills.aggregate(Sum('Cost'))['Cost__sum'] or 0
    avg_cost = waybills.aggregate(Avg('Cost'))['Cost__avg'] or 0
    total_distance = waybills.aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
    
    # Cities for filters
    cities = City.objects.all().order_by('name')
    
    # Pagination
    paginator = Paginator(waybills, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'company': company,
        'page_obj': page_obj,
        'search_query': search_query,
        'date_from': date_from,
        'date_to': date_to,
        'from_city': from_city,
        'to_city': to_city,
        'total_count': total_count,
        'total_cost': total_cost,
        'avg_cost': avg_cost,
        'total_distance': total_distance,
        'cities': cities,
    }
    return render(request, 'app/waybills_out.html', context)

@login_required
@company_required
def company_waybill_detail(request, pk):
    """View regular waybill details"""
    company = request.company
    waybill = get_object_or_404(
        TruckWayBill.objects.select_related(
            'fromCity', 'toCity', 'Driver', 'created_by'
        ),
        pk=pk,
        Comapny=company
    )
    
    context = {
        'company': company,
        'waybill': waybill,
    }
    return render(request, 'app/waybill_detail.html', context)

@login_required
@company_required
def company_waybill_out_detail(request, pk):
    """View external waybill details"""
    company = request.company
    waybill = get_object_or_404(
        TruckWayBillOut.objects.select_related(
            'fromCity', 'toCity', 'created_by'
        ),
        pk=pk,
        Comapny=company
    )
    
    context = {
        'company': company,
        'waybill': waybill,
    }
    return render(request, 'app/waybill_out_detail.html', context)

@login_required
@company_required
def company_reports(request):
    """Generate reports for the company"""
    company = request.company
    
    # Get date range from request
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=30)  # Default to last 30 days
    
    date_from = request.GET.get('date_from', start_date.strftime('%Y-%m-%d'))
    date_to = request.GET.get('date_to', end_date.strftime('%Y-%m-%d'))
    
    report_type = request.GET.get('type', 'summary')
    
    # Base querysets with date filter
    waybills_qs = TruckWayBill.objects.filter(
        Comapny=company,
        created_at__date__gte=date_from,
        created_at__date__lte=date_to
    )
    
    waybills_out_qs = TruckWayBillOut.objects.filter(
        Comapny=company,
        created_at__date__gte=date_from,
        created_at__date__lte=date_to
    )
    
    if report_type == 'summary':
        # Summary report
        total_waybills = waybills_qs.count()
        total_waybills_out = waybills_out_qs.count()
        total_cost = waybills_qs.aggregate(Sum('Cost'))['Cost__sum'] or 0
        total_cost_out = waybills_out_qs.aggregate(Sum('Cost'))['Cost__sum'] or 0
        total_distance = waybills_qs.aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
        total_distance_out = waybills_out_qs.aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
        avg_cost = waybills_qs.aggregate(Avg('Cost'))['Cost__avg'] or 0
        
        context = {
            'company': company,
            'date_from': date_from,
            'date_to': date_to,
            'total_waybills': total_waybills,
            'total_waybills_out': total_waybills_out,
            'total_cost': total_cost,
            'total_cost_out': total_cost_out,
            'total_distance': total_distance,
            'total_distance_out': total_distance_out,
            'avg_cost': avg_cost,
            'report_type': 'summary',
        }
        
    elif report_type == 'daily':
        # Daily breakdown
        daily_stats = []
        current_date = datetime.strptime(date_from, '%Y-%m-%d').date()
        end_date_obj = datetime.strptime(date_to, '%Y-%m-%d').date()
        
        while current_date <= end_date_obj:
            day_waybills = waybills_qs.filter(created_at__date=current_date)
            day_waybills_out = waybills_out_qs.filter(created_at__date=current_date)
            
            daily_stats.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'waybills_count': day_waybills.count(),
                'waybills_out_count': day_waybills_out.count(),
                'total_cost': day_waybills.aggregate(Sum('Cost'))['Cost__sum'] or 0,
                'total_cost_out': day_waybills_out.aggregate(Sum('Cost'))['Cost__sum'] or 0,
            })
            current_date += timedelta(days=1)
        
        context = {
            'company': company,
            'date_from': date_from,
            'date_to': date_to,
            'daily_stats': daily_stats,
            'report_type': 'daily',
        }
        
    elif report_type == 'destinations':
        # Top destinations
        top_destinations = waybills_qs.values(
            'toCity__name'
        ).annotate(
            count=Count('id'),
            total_cost=Sum('Cost'),
            avg_cost=Avg('Cost')
        ).order_by('-count')[:20]
        
        context = {
            'company': company,
            'date_from': date_from,
            'date_to': date_to,
            'top_destinations': top_destinations,
            'report_type': 'destinations',
        }
    
    elif report_type == 'drivers':
        # Top drivers (for regular waybills)
        top_drivers = waybills_qs.values(
            'Driver__name',
            'Driver__phone'
        ).annotate(
            count=Count('id'),
            total_cost=Sum('Cost'),
            total_distance=Sum('DistanceKM')
        ).order_by('-count')[:20]
        
        context = {
            'company': company,
            'date_from': date_from,
            'date_to': date_to,
            'top_drivers': top_drivers,
            'report_type': 'drivers',
        }
    
    return render(request, 'app/reports.html', context)

@login_required
@company_required
def company_logout(request):
    """Logout for company users"""
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, "تم تسجيل الخروج بنجاح")
    return redirect('app:company_login')

from django.contrib.auth import authenticate, login

def company_login(request):
    """تسجيل دخول الشركات"""
    # إذا كان المستخدم مسجل الدخول بالفعل وله شركة، نوجهه للوحة التحكم
    if request.user.is_authenticated:
        try:
            company = Company.objects.get(User=request.user)
            return redirect('app:company_dashboard')
        except Company.DoesNotExist:
            # إذا كان المستخدم مسجل لكن ليس لديه شركة، نسجله خروج
            from django.contrib.auth import logout
            logout(request)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        remember = request.POST.get('remember')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            try:
                company = Company.objects.get(User=user)
                login(request, user)
                
                # تذكرني - مدة الجلسة
                if not remember:
                    # جلسة للمتصفح فقط (تنتهي بإغلاق المتصفح)
                    request.session.set_expiry(0)
                else:
                    # جلسة لمدة أسبوعين
                    request.session.set_expiry(1209600)
                
                messages.success(
                    request, 
                    f'<i class="fas fa-check-circle"></i> مرحباً بك {company.name} في نظام الشركات'
                )
                return redirect('app:company_dashboard')
                
            except Company.DoesNotExist:
                messages.error(
                    request, 
                    '<i class="fas fa-exclamation-circle"></i> هذا المستخدم ليس لديه صلاحية الدخول كشركة'
                )
        else:
            messages.error(
                request, 
                '<i class="fas fa-exclamation-circle"></i> اسم المستخدم أو كلمة المرور غير صحيحة'
            )
    
    return render(request, 'app/company_login.html')

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum
from .models import Maintenance, TruckWayBill

@login_required
def maintenance_reminder(request):
    # استعلام عن جميع سجلات الصيانة التي لم يُحدد لها تاريخ صيانة قادم (datepross فارغ)
    maintenances = Maintenance.objects.filter(datepross__isnull=True).select_related(
        'Car', 'Car__hisdriver', 'Equipment', 'Equipment__type', 'partCar'
    )

    reminders = []
    for m in maintenances:
        car = m.Car
        equipment = m.Equipment
        last_date = m.date
        print(last_date)
        today = timezone.now().date()

        # حساب القيمة الحالية حسب نوع العداد (وقت أو مسافة)
        if equipment.type.Counttype == 'Time':
            # عدد الأيام منذ آخر صيانة
            elapsed = (today - last_date).days
        else:  # distance
            # الحصول على السائق المرتبط بالسيارة
            
            if car:
                # جمع مسافات جميع رحلات هذا السائق بعد تاريخ آخر صيانة
                total_distance = TruckWayBill.objects.filter(
    car=car,
    created_at__gte=last_date  # last_date هو DateTime
).aggregate(Sum('DistanceKM'))['DistanceKM__sum'] or 0
                total_distance1=TruckWayBill.objects.filter(
    car=car,
    created_at__gte=last_date  # last_date هو DateTime
)                
                print(last_date)
                for i in total_distance1:
                    print(i.created_at)

                
  

            else:
                # إذا لم يكن للسيارة سائق، نفترض المسافة = 0
                total_distance = 0
            elapsed = total_distance
        
        # تحديد مستوى التنبيه بناءً على القيم الحدية
        alert_level = 'normal'
        if elapsed > equipment.CounttoChange:
            alert_level = 'danger'  # أحمر
        elif elapsed > equipment.CounttoNotif:
            alert_level = 'warning'  # أصفر

        reminders.append({
            'maintenance': m,
            'elapsed': elapsed,
            'alert_level': alert_level,
        })

    context = {
        'reminders': reminders,
    }
    return render(request, 'maintenances/maintenance_reminder.html', context)

@login_required
def update_maintenance(request, pk):
    # تحديث تاريخ الصيانة القادمة (datepross) إلى اليوم
    maintenance = get_object_or_404(Maintenance, pk=pk)
    maintenance.datepross = timezone.now().date()
    maintenance.save()
    return redirect('app:maintenance_reminder')

# views.py - أضف هذه الدالة

@login_required
def car_maintenance_detail(request, car_id):
    """عرض جميع سجلات الصيانة لسيارة محددة مع إمكانية التصفية"""
    car = get_object_or_404(Car, pk=car_id)
    
    # قاعدة البيانات الأساسية: جميع سجلات الصيانة لهذه السيارة
    maintenances = Maintenance.objects.filter(
        Car=car
    ).select_related('Equipment', 'Equipment__type', 'partCar').order_by('-date', '-datepross')
    
    # فلترة حسب قطعة الغيار
    part_filter = request.GET.get('part', '')
    if part_filter:
        maintenances = maintenances.filter(partCar_id=part_filter)
    
    # فلترة حسب نوع المعدة
    equipment_type_filter = request.GET.get('equipment_type', '')
    if equipment_type_filter:
        maintenances = maintenances.filter(Equipment__type_id=equipment_type_filter)
    
    # فلترة حسب اسم المعدة (بحث)
    equipment_search = request.GET.get('equipment_search', '')
    if equipment_search:
        maintenances = maintenances.filter(
            Q(Equipment__name__icontains=equipment_search) |
            Q(Equipment__model__icontains=equipment_search)
        )
    
    # فلترة حسب التاريخ
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        maintenances = maintenances.filter(date__date__gte=date_from)
    if date_to:
        maintenances = maintenances.filter(date__date__lte=date_to)
    
    # فلترة حسب تاريخ المعالجة
    pross_date_from = request.GET.get('pross_date_from', '')
    pross_date_to = request.GET.get('pross_date_to', '')
    
    if pross_date_from:
        maintenances = maintenances.filter(datepross__gte=pross_date_from)
    if pross_date_to:
        maintenances = maintenances.filter(datepross__lte=pross_date_to)
    
    # فلترة حسب الحالة (هل تمت المعالجة أم لا)
    pross_status = request.GET.get('pross_status', '')
    if pross_status == 'done':
        maintenances = maintenances.filter(datepross__isnull=False)
    elif pross_status == 'pending':
        maintenances = maintenances.filter(datepross__isnull=True)
    
    # إحصائيات
    total_count = maintenances.count()
    pending_count = maintenances.filter(datepross__isnull=True).count()
    done_count = maintenances.filter(datepross__isnull=False).count()
    
    # إحصائيات حسب قطعة الغيار
    parts_stats = maintenances.values(
        'partCar__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # إحصائيات حسب نوع المعدة
    equipment_type_stats = maintenances.values(
        'Equipment__type__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # الحصول على قوائم للفلترة
    parts = partCar.objects.all().order_by('name')
    equipment_types = Equipmenttype.objects.all().order_by('name')
    
    # الترقيم
    paginator = Paginator(maintenances, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'car': car,
        'page_obj': page_obj,
        'total_count': total_count,
        'pending_count': pending_count,
        'done_count': done_count,
        'parts_stats': parts_stats,
        'equipment_type_stats': equipment_type_stats,
        'parts': parts,
        'equipment_types': equipment_types,
        'part_filter': part_filter,
        'equipment_type_filter': equipment_type_filter,
        'equipment_search': equipment_search,
        'date_from': date_from,
        'date_to': date_to,
        'pross_date_from': pross_date_from,
        'pross_date_to': pross_date_to,
        'pross_status': pross_status,
    }
    return render(request, 'cars/car_maintenance_detail.html', context)

@login_required
def car_equipment_cost(request, car_id):
    """عرض تكلفة قطع الغيار لسيارة محددة مع إمكانية التصفية حسب التاريخ"""
    car = get_object_or_404(Car, pk=car_id)
    
    # الحصول على جميع سجلات الصيانة لهذه السيارة
    maintenances = Maintenance.objects.filter(
        Car=car
    ).select_related('Equipment', 'Equipment__type', 'partCar').order_by('-date')
    
    # فلترة حسب التاريخ
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        maintenances = maintenances.filter(date__date__gte=date_from)
    if date_to:
        maintenances = maintenances.filter(date__date__lte=date_to)
    
    # فلترة حسب نوع المعدة
    equipment_type_filter = request.GET.get('equipment_type', '')
    if equipment_type_filter:
        maintenances = maintenances.filter(Equipment__type_id=equipment_type_filter)
    
    # فلترة حسب قطعة الغيار
    part_filter = request.GET.get('part', '')
    if part_filter:
        maintenances = maintenances.filter(partCar_id=part_filter)
    
    # تجميع المعدات الفريدة المستخدمة في الصيانة
    equipment_list = []
    equipment_ids = set()
    
    for maintenance in maintenances:
        equipment = maintenance.Equipment
        if equipment.id not in equipment_ids:
            equipment_ids.add(equipment.id)
            
            # الحصول على آخر سعر شراء مكتمل
            last_price = equipment.last_purchase_price
            last_date = equipment.last_purchase_date
            
            # حساب عدد مرات استخدام هذه المعدة في الصيانة
            usage_count = maintenances.filter(Equipment=equipment).count()
            
            # حساب إجمالي تكلفة الصيانة لهذه المعدة
            total_maintenance_cost = usage_count * last_price if last_price > 0 else 0
            
            equipment_list.append({
                'equipment': equipment,
                'last_price': last_price,
                'last_date': last_date,
                'usage_count': usage_count,
                'total_cost': total_maintenance_cost,
                'type_name': equipment.type.name if equipment.type else 'غير محدد',
            })
    
    # ترتيب حسب التكلفة الإجمالية
    equipment_list.sort(key=lambda x: x['total_cost'], reverse=True)
    
    # إحصائيات إجمالية
    total_equipment = len(equipment_list)
    total_usage = sum(item['usage_count'] for item in equipment_list)
    total_cost = sum(item['total_cost'] for item in equipment_list)
    
    # المعدات ذات التكلفة العالية
    high_cost_equipment = [item for item in equipment_list if item['total_cost'] > 1000]
    
    # الحصول على قوائم للفلترة
    equipment_types = Equipmenttype.objects.all().order_by('name')
    parts = partCar.objects.all().order_by('name')
    
    context = {
        'car': car,
        'equipment_list': equipment_list,
        'total_equipment': total_equipment,
        'total_usage': total_usage,
        'total_cost': total_cost,
        'high_cost_count': len(high_cost_equipment),
        'date_from': date_from,
        'date_to': date_to,
        'equipment_type_filter': equipment_type_filter,
        'part_filter': part_filter,
        'equipment_types': equipment_types,
        'parts': parts,
    }
    
    return render(request, 'cars/car_equipment_cost.html', context)

# views.py - أضف هذه الدوال

from django.db.models import Q, Sum, F, OuterRef, Subquery
from django.utils import timezone
from datetime import datetime, timedelta
# views.py - تحديث دالة equipment_inventory

@login_required
def equipment_inventory(request):
    """عرض المخزون لكل قطع الغيار (المشتريات - الصيانة)"""
    
    # الحصول على جميع المعدات
    equipment_list = Equipment.objects.all().select_related('type').order_by('name')
    
    # فلترة حسب نوع المعدة
    type_filter = request.GET.get('type', '')
    if type_filter:
        equipment_list = equipment_list.filter(type_id=type_filter)
    
    # فلترة حسب البحث
    search_query = request.GET.get('search', '')
    if search_query:
        equipment_list = equipment_list.filter(
            Q(name__icontains=search_query) |
            Q(model__icontains=search_query) |
            Q(type__name__icontains=search_query)
        )
    
    # تحويل QuerySet إلى قائمة للحسابات (لكننا نحتاج الاحتفاظ بـ QuerySet للـ Pagination)
    equipment_items = list(equipment_list)
    
    # فلترة حسب حالة المخزون (يتم بعد تحويل QuerySet)
    stock_status = request.GET.get('stock_status', '')
    
    # إحصائيات عامة
    total_equipment = equipment_list.count()
    
    # حساب الإحصائيات باستخدام loop على القائمة
    total_available = 0
    total_out_of_stock = 0
    total_low_stock = 0
    total_purchased_all = 0
    total_maintenance_all = 0
    total_available_all = 0
    
    # قائمة المعدات بعد تطبيق فلتر الحالة
    filtered_equipment = []
    
    for eq in equipment_items:
        # تحديث القيم الإجمالية
        total_purchased_all += eq.total_purchased
        total_maintenance_all += eq.total_maintenance
        total_available_all += eq.available_quantity
        
        # تطبيق فلتر الحالة
        if stock_status == 'available' and eq.is_available:
            filtered_equipment.append(eq)
        elif stock_status == 'out_of_stock' and not eq.is_available:
            filtered_equipment.append(eq)
        elif stock_status == 'low_stock' and eq.low_stock:
            filtered_equipment.append(eq)
        elif not stock_status:
            filtered_equipment.append(eq)
        
        # حساب إحصائيات الحالة
        if eq.is_available:
            total_available += 1
        else:
            total_out_of_stock += 1
        
        if eq.low_stock:
            total_low_stock += 1
    
    # أنواع المعدات للفلترة
    equipment_types = Equipmenttype.objects.all().order_by('name')
    
    # ترتيب حسب الكمية المتاحة
    sort_by = request.GET.get('sort', 'name')
    if sort_by == 'available_desc':
        filtered_equipment.sort(key=lambda x: x.available_quantity, reverse=True)
    elif sort_by == 'available_asc':
        filtered_equipment.sort(key=lambda x: x.available_quantity)
    elif sort_by == 'purchased_desc':
        filtered_equipment.sort(key=lambda x: x.total_purchased, reverse=True)
    elif sort_by == 'maintenance_desc':
        filtered_equipment.sort(key=lambda x: x.total_maintenance, reverse=True)
    else:
        filtered_equipment.sort(key=lambda x: x.name)
    
    # الترقيم
    from django.core.paginator import Paginator
    paginator = Paginator(filtered_equipment, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'total_equipment': total_equipment,
        'total_available': total_available,
        'total_out_of_stock': total_out_of_stock,
        'total_low_stock': total_low_stock,
        'total_purchased_all': total_purchased_all,
        'total_maintenance_all': total_maintenance_all,
        'total_available_all': total_available_all,
        'equipment_types': equipment_types,
        'type_filter': type_filter,
        'stock_status': stock_status,
        'search_query': search_query,
        'sort_by': sort_by,
    }
    return render(request, 'app/equipment_inventory.html', context)# views.py - تحديث دالة equipment_purchases_detail مع إصلاح مشكلة aggregate

from django.db.models import Q, Sum, F, Count, Avg, Value, FloatField
from django.db.models.functions import Coalesce

@login_required
def equipment_purchases_detail(request, equipment_id):
    """عرض تفاصيل طلبات الشراء قطع الغيار محددة مع إمكانية التصفية"""
    equipment = get_object_or_404(Equipment, pk=equipment_id)
    
    # جميع طلبات الشراء لهذه المعدة
    purchases = OrderBuy.objects.filter(
        equipment=equipment
    ).select_related('shop').order_by('-date', '-id')
    
    # فلترة حسب الحالة
    state_filter = request.GET.get('state', '')
    if state_filter:
        purchases = purchases.filter(state=state_filter)
    
    # فلترة حسب الورشة
    shop_filter = request.GET.get('shop', '')
    if shop_filter:
        purchases = purchases.filter(shop_id=shop_filter)
    
    # فلترة حسب التاريخ
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if date_from:
        purchases = purchases.filter(date__gte=date_from)
    if date_to:
        purchases = purchases.filter(date__lte=date_to)
    
    # فلترة حسب السنة
    year_filter = request.GET.get('year', '')
    if year_filter:
        purchases = purchases.filter(date__year=year_filter)
    
    # فلترة حسب الشهر
    month_filter = request.GET.get('month', '')
    if month_filter:
        purchases = purchases.filter(date__month=month_filter)
    
    # إحصائيات - نستخدم طريقتين مختلفتين لتجنب مشكلة aggregate
    total_purchases = purchases.count()
    total_completed = purchases.filter(state='Complate').count()
    total_pending = purchases.filter(state='Pending').count()
    total_cancelled = purchases.filter(state='Cancel').count()
    
    # حساب إجمالي الكمية - الطريقة الصحيحة
    total_quantity = purchases.aggregate(total=Sum('count'))['total'] or 0
    
    # حساب إجمالي التكلفة - نستخدم حلقة بدلاً من aggregate مع العمليات الحسابية
    total_cost = 0
    completed_quantity = 0
    completed_cost = 0
    price_sum = 0
    price_count = 0
    
    for order in purchases:
        order_total = order.price * order.count
        total_cost += order_total
        
        if order.state == 'Complate':
            completed_quantity += order.count
            completed_cost += order_total
            price_sum += order.price
            price_count += 1
    
    # متوسط السعر للمكتملة فقط
    avg_price = price_sum / price_count if price_count > 0 else 0
    
    # آخر 5 طلبات
    recent_purchases = purchases[:10]
    
    # إحصائيات حسب الورشة - نستخدم طريقة مختلفة
    shops_data = {}
    for order in purchases:
        shop_name = order.shop.name
        if shop_name not in shops_data:
            shops_data[shop_name] = {
                'count': 0,
                'total_quantity': 0,
                'total_cost': 0
            }
        shops_data[shop_name]['count'] += 1
        shops_data[shop_name]['total_quantity'] += order.count
        shops_data[shop_name]['total_cost'] += order.price * order.count
    
    shop_stats = [
        {
            'shop__name': name,
            'count': data['count'],
            'total_quantity': data['total_quantity'],
            'total_cost': data['total_cost']
        }
        for name, data in shops_data.items()
    ]
    shop_stats.sort(key=lambda x: x['total_cost'], reverse=True)
    
    # إحصائيات حسب السنة
    years_data = {}
    for order in purchases:
        year = order.date.year
        if year not in years_data:
            years_data[year] = {
                'count': 0,
                'total_quantity': 0,
                'total_cost': 0
            }
        years_data[year]['count'] += 1
        years_data[year]['total_quantity'] += order.count
        years_data[year]['total_cost'] += order.price * order.count
    
    year_stats = [
        {
            'date__year': year,
            'count': data['count'],
            'total_quantity': data['total_quantity'],
            'total_cost': data['total_cost']
        }
        for year, data in years_data.items()
    ]
    year_stats.sort(key=lambda x: x['date__year'], reverse=True)
    
    # قوائم للفلترة
    shops = Shop.objects.all().order_by('name')
    
    # السنوات المتاحة
    available_years = sorted(set(purchases.values_list('date__year', flat=True).distinct()), reverse=True)
    
    # الأشهر
    months = [
        {'number': 1, 'name': 'يناير'},
        {'number': 2, 'name': 'فبراير'},
        {'number': 3, 'name': 'مارس'},
        {'number': 4, 'name': 'أبريل'},
        {'number': 5, 'name': 'مايو'},
        {'number': 6, 'name': 'يونيو'},
        {'number': 7, 'name': 'يوليو'},
        {'number': 8, 'name': 'أغسطس'},
        {'number': 9, 'name': 'سبتمبر'},
        {'number': 10, 'name': 'أكتوبر'},
        {'number': 11, 'name': 'نوفمبر'},
        {'number': 12, 'name': 'ديسمبر'},
    ]
    
    # الترقيم
    paginator = Paginator(purchases, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'equipment': equipment,
        'page_obj': page_obj,
        'total_purchases': total_purchases,
        'total_completed': total_completed,
        'total_pending': total_pending,
        'total_cancelled': total_cancelled,
        'total_quantity': total_quantity,
        'total_cost': total_cost,
        'completed_quantity': completed_quantity,
        'completed_cost': completed_cost,
        'avg_price': avg_price,
        'recent_purchases': recent_purchases,
        'shop_stats': shop_stats[:10],  # نأخذ أول 10 فقط
        'year_stats': year_stats,
        'shops': shops,
        'available_years': available_years,
        'months': months,
        'state_filter': state_filter,
        'shop_filter': shop_filter,
        'date_from': date_from,
        'date_to': date_to,
        'year_filter': year_filter,
        'month_filter': month_filter,
    }
    return render(request, 'app/equipment_purchases_detail.html', context)