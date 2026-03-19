from django import forms
from .models import *
from django.utils import timezone 
class CompanyForm(forms.ModelForm):
    username = forms.CharField(max_length=150, label="Username")
    password = forms.CharField(widget=forms.PasswordInput(), label="Password", required=False)
    email = forms.EmailField(label="Email", required=False)
    
    class Meta:
        model = Company
        fields = ['name','phone']
    
    def __init__(self, *args, **kwargs):
        self.instance = kwargs.get('instance', None)
        super().__init__(*args, **kwargs)
        
        # If editing, populate user fields
        if self.instance and self.instance.pk:
            self.fields['username'].initial = self.instance.User.username
            self.fields['email'].initial = self.instance.User.email
            self.fields['password'].required = False
            self.fields['password'].help_text = "Leave blank to keep current password"
    
    def clean_username(self):
        username = self.cleaned_data['username']
        # Check if username exists (excluding current user if editing)
        if self.instance and self.instance.pk:
            if User.objects.exclude(pk=self.instance.User.pk).filter(username=username).exists():
                raise forms.ValidationError("Username already exists")
        else:
            if User.objects.filter(username=username).exists():
                raise forms.ValidationError("Username already exists")
        return username
    
    def save(self, commit=True):
        company = super().save(commit=False)
        
        if not company.pk:  # Creating new company
            user = User.objects.create_user(
                username=self.cleaned_data['username'],
                password=self.cleaned_data['password'],
                email=self.cleaned_data.get('email', '')
            )
            company.User = user
        else:  # Updating existing company
            user = company.User
            user.username = self.cleaned_data['username']
            user.email = self.cleaned_data.get('email', '')
            if self.cleaned_data['password']:
                user.set_password(self.cleaned_data['password'])
            user.save()
        
        if commit:
            company.save()
        return company


class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = ['fullname', 'idNumber', 'Nationality', 'phone']
        labels = {
            'fullname': 'Full Name',
            'idNumber': 'ID Number',
            'Nationality': 'Nationality',
            'phone': 'Phone Number'
        }
        widgets = {
            'fullname': forms.TextInput(attrs={'placeholder': 'Enter full name'}),
            'idNumber': forms.TextInput(attrs={'placeholder': 'Enter ID number'}),
            'Nationality': forms.TextInput(attrs={'placeholder': 'Enter nationality'}),
            'phone': forms.TextInput(attrs={'placeholder': 'Enter phone number'}),
        }
    
    def clean_idNumber(self):
        idNumber = self.cleaned_data.get('idNumber')
        # Check if ID number already exists (excluding current instance if editing)
        if self.instance.pk:
            if Driver.objects.exclude(pk=self.instance.pk).filter(idNumber=idNumber).exists():
                raise forms.ValidationError("This ID number is already registered.")
        else:
            if Driver.objects.filter(idNumber=idNumber).exists():
                raise forms.ValidationError("This ID number is already registered.")
        return idNumber
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # Basic phone validation - you can customize this based on your needs
        if phone and not phone.isdigit():
            raise forms.ValidationError("Phone number should contain only digits.")
        return phone


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ['kind', 'IDCar', 'hisdriver']
        labels = {
            'kind': 'Car Kind/Type',
            'IDCar': 'Car ID/Plate Number',
            'hisdriver': 'Assigned Driver'
        }
        widgets = {
            'kind': forms.TextInput(attrs={'placeholder': 'Enter car type (e.g., Truck, Van)'}),
            'IDCar': forms.TextInput(attrs={'placeholder': 'Enter car ID or plate number'}),
            'hisdriver': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show drivers that are not already assigned to a car (optional)
        # You can modify this based on your business logic
        self.fields['hisdriver'].queryset = Driver.objects.all().order_by('fullname')
        self.fields['hisdriver'].empty_label = "-- No Driver Assigned --"
    
    def clean_IDCar(self):
        IDCar = self.cleaned_data.get('IDCar')
        # Check if car ID already exists (excluding current instance if editing)
        if self.instance.pk:
            if Car.objects.exclude(pk=self.instance.pk).filter(IDCar=IDCar).exists():
                raise forms.ValidationError("This Car ID/Plate number is already registered.")
        else:
            if Car.objects.filter(IDCar=IDCar).exists():
                raise forms.ValidationError("This Car ID/Plate number is already registered.")
        return IDCar



class CityForm(forms.ModelForm):
    class Meta:
        model = City
        fields = ['name', 'latitude', 'longitude']
        labels = {
            'name': 'City Name',
            'latitude': 'Latitude',
            'longitude': 'Longitude'
        }
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Enter city name'}),
            'latitude': forms.NumberInput(attrs={'placeholder': 'e.g., 24.7136', 'step': 'any'}),
            'longitude': forms.NumberInput(attrs={'placeholder': 'e.g., 46.6753', 'step': 'any'}),
        }
    
    def clean_name(self):
        name = self.cleaned_data.get('name')
        # Check if city name already exists (excluding current instance if editing)
        if self.instance.pk:
            if City.objects.exclude(pk=self.instance.pk).filter(name__iexact=name).exists():
                raise forms.ValidationError("A city with this name already exists.")
        else:
            if City.objects.filter(name__iexact=name).exists():
                raise forms.ValidationError("A city with this name already exists.")
        return name
    
    def clean_latitude(self):
        latitude = self.cleaned_data.get('latitude')
        if latitude is not None and (latitude < -90 or latitude > 90):
            raise forms.ValidationError("Latitude must be between -90 and 90.")
        return latitude
    
    def clean_longitude(self):
        longitude = self.cleaned_data.get('longitude')
        if longitude is not None and (longitude < -180 or longitude > 180):
            raise forms.ValidationError("Longitude must be between -180 and 180.")
        return longitude


class TruckWayBillForm(forms.ModelForm):
    class Meta:
        model = TruckWayBill
        fields = ['SalesOrder', 'SalesOffice', 'fromCity', 'toCity', 'Comapny', 
                 'Driver', 'DistanceKM', 'Cost', 'DeliveryNots','AdditionalService']
        labels = {
            'SalesOrder': 'Category',
            'SalesOffice': 'Goods Type',
            'fromCity': 'From City',
            'toCity': 'To City',
            'Comapny': 'Company',
            'Driver': 'Driver',
            'DistanceKM': 'Distance (KM)',
            'Cost': 'Cost',
            'DeliveryNots': 'DeliveryNots',
            'AdditionalService' : 'AdditionalService'
        }
        widgets = {
            'SalesOrder': forms.TextInput(attrs={'placeholder': 'Enter SalesOrder'}),
            'SalesOffice': forms.TextInput(attrs={'placeholder': 'Enter SalesOffice'}),
            'DistanceKM': forms.NumberInput(attrs={'placeholder': 'Enter distance in KM', 'min': '0'}),
            'Cost': forms.NumberInput(attrs={'placeholder': 'Enter cost', 'step': '0.01', 'min': '0'}),
            'DeliveryNots': forms.Textarea(attrs={'placeholder': 'Enter any notes...', 'rows': 3}),
            'AdditionalService': forms.Textarea(attrs={'placeholder': 'Enter any AdditionalService...', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Order dropdowns alphabetically
        self.fields['fromCity'].queryset = City.objects.all().order_by('name')
        self.fields['toCity'].queryset = City.objects.all().order_by('name')
        self.fields['Comapny'].queryset = Company.objects.select_related('User').all().order_by('name')
        self.fields['Driver'].queryset = Driver.objects.all().order_by('fullname')
        
        # Add empty labels
        self.fields['fromCity'].empty_label = "-- Select From City --"
        self.fields['toCity'].empty_label = "-- Select To City --"
        self.fields['Comapny'].empty_label = "-- Select Company --"
        self.fields['Driver'].empty_label = "-- Select Driver --"
    
    def clean(self):
        cleaned_data = super().clean()
        from_city = cleaned_data.get('fromCity')
        to_city = cleaned_data.get('toCity')
        
        # Validate that from and to cities are different
        if from_city and to_city and from_city == to_city:
            raise forms.ValidationError("From City and To City cannot be the same.")
        
        return cleaned_data
    
    def clean_DistanceKM(self):
        distance = self.cleaned_data.get('DistanceKM')
        if distance < 0:
            raise forms.ValidationError("Distance cannot be negative.")
        return distance
    
    def clean_Cost(self):
        cost = self.cleaned_data.get('Cost')
        if cost < 0:
            raise forms.ValidationError("Cost cannot be negative.")
        return cost
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user and not instance.pk:  # Only set created_by on creation
            instance.created_by = self.user
        if commit:
            instance.save()
        return instance


class TruckWayBillFilterForm(forms.Form):
    """Form for filtering waybills"""
    # category = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Category'}))
    # goods_type = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Goods Type'}))
    from_city = forms.ModelChoiceField(queryset=City.objects.all(), required=False, empty_label="All From Cities")
    to_city = forms.ModelChoiceField(queryset=City.objects.all(), required=False, empty_label="All To Cities")
    company = forms.ModelChoiceField(queryset=Company.objects.all(), required=False, empty_label="All Companies")
    driver = forms.ModelChoiceField(queryset=Driver.objects.all(), required=False, empty_label="All Drivers")
    date_from = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    date_to = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    min_cost = forms.FloatField(required=False, widget=forms.NumberInput(attrs={'placeholder': 'Min Cost'}))
    max_cost = forms.FloatField(required=False, widget=forms.NumberInput(attrs={'placeholder': 'Max Cost'}))

from django import forms
from .models import TruckWayBillOut, City, Company

class TruckWayBillOutForm(forms.ModelForm):
    class Meta:
        model = TruckWayBillOut
        fields = [
            'SalesOrder', 'SalesOffice', 'fromCity', 'toCity', 'Comapny',
            'fullnameDriver', 'idNumberDriver', 'NationalityDriver', 'phoneDriver',
            'kindCar', 'IDCar', 'DistanceKM', 'Cost', 'DeliveryNots', 'AdditionalService'
        ]
        labels = {
            'SalesOrder': 'رقم أمر البيع',
            'SalesOffice': 'مكتب المبيعات',
            'fromCity': 'مدينة الانطلاق',
            'toCity': 'مدينة الوصول',
            'Comapny': 'الشركة',
            'fullnameDriver': 'اسم السائق الكامل',
            'idNumberDriver': 'رقم هوية السائق',
            'NationalityDriver': 'جنسية السائق',
            'phoneDriver': 'رقم هاتف السائق',
            'kindCar': 'نوع السيارة',
            'IDCar': 'رقم السيارة/اللوحة',
            'DistanceKM': 'المسافة (كم)',
            'Cost': 'التكلفة',
            'DeliveryNots': 'ملاحظات التسليم',
            'AdditionalService': 'خدمات إضافية'
        }
        widgets = {
            'SalesOrder': forms.TextInput(attrs={'placeholder': 'أدخل رقم أمر البيع', 'class': 'form-control'}),
            'SalesOffice': forms.TextInput(attrs={'placeholder': 'أدخل مكتب المبيعات', 'class': 'form-control'}),
            'fromCity': forms.Select(attrs={'class': 'form-control'}),
            'toCity': forms.Select(attrs={'class': 'form-control'}),
            'Comapny': forms.Select(attrs={'class': 'form-control'}),
            'fullnameDriver': forms.TextInput(attrs={'placeholder': 'أدخل اسم السائق الكامل', 'class': 'form-control'}),
            'idNumberDriver': forms.TextInput(attrs={'placeholder': 'أدخل رقم هوية السائق', 'class': 'form-control'}),
            'NationalityDriver': forms.TextInput(attrs={'placeholder': 'أدخل جنسية السائق', 'class': 'form-control'}),
            'phoneDriver': forms.TextInput(attrs={'placeholder': 'أدخل رقم هاتف السائق', 'class': 'form-control'}),
            'kindCar': forms.TextInput(attrs={'placeholder': 'أدخل نوع السيارة', 'class': 'form-control'}),
            'IDCar': forms.TextInput(attrs={'placeholder': 'أدخل رقم السيارة/اللوحة', 'class': 'form-control'}),
            'DistanceKM': forms.NumberInput(attrs={'placeholder': 'المسافة بالكيلومتر', 'min': '0', 'class': 'form-control'}),
            'Cost': forms.NumberInput(attrs={'placeholder': 'أدخل التكلفة', 'step': '0.01', 'min': '0', 'class': 'form-control'}),
            'DeliveryNots': forms.Textarea(attrs={'placeholder': 'أدخل ملاحظات التسليم...', 'rows': 3, 'class': 'form-control'}),
            'AdditionalService': forms.Textarea(attrs={'placeholder': 'أدخل الخدمات الإضافية...', 'rows': 3, 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # ترتيب القوائم المنسدلة أبجدياً
        self.fields['fromCity'].queryset = City.objects.all().order_by('name')
        self.fields['toCity'].queryset = City.objects.all().order_by('name')
        self.fields['Comapny'].queryset = Company.objects.select_related('User').all().order_by('name')
        
        # إضافة خيارات فارغة
        self.fields['fromCity'].empty_label = "-- اختر مدينة الانطلاق --"
        self.fields['toCity'].empty_label = "-- اختر مدينة الوصول --"
        self.fields['Comapny'].empty_label = "-- اختر الشركة --"
    
    def clean(self):
        cleaned_data = super().clean()
        from_city = cleaned_data.get('fromCity')
        to_city = cleaned_data.get('toCity')
        
        # التحقق من أن مدينتي الانطلاق والوصول مختلفتان
        if from_city and to_city and from_city == to_city:
            raise forms.ValidationError("مدينة الانطلاق والوصول لا يمكن أن تكونا نفس المدينة.")
        
        return cleaned_data
    
    def clean_DistanceKM(self):
        distance = self.cleaned_data.get('DistanceKM')
        if distance and distance < 0:
            raise forms.ValidationError("المسافة لا يمكن أن تكون سالبة.")
        return distance
    
    def clean_Cost(self):
        cost = self.cleaned_data.get('Cost')
        if cost and cost < 0:
            raise forms.ValidationError("التكلفة لا يمكن أن تكون سالبة.")
        return cost
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user and not instance.pk:  # فقط عند الإنشاء
            instance.created_by = self.user
        if commit:
            instance.save()
        return instance


class TruckWayBillOutFilterForm(forms.Form):
    """Form for filtering out waybills"""
    from_city = forms.ModelChoiceField(queryset=City.objects.all(), required=False, empty_label="All From Cities", widget=forms.Select(attrs={'class': 'form-control'}))
    to_city = forms.ModelChoiceField(queryset=City.objects.all(), required=False, empty_label="All To Cities", widget=forms.Select(attrs={'class': 'form-control'}))
    company = forms.ModelChoiceField(queryset=Company.objects.all(), required=False, empty_label="All Companies", widget=forms.Select(attrs={'class': 'form-control'}))
    driver_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Driver Name', 'class': 'form-control'}))
    car_id = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Car ID', 'class': 'form-control'}))
    date_from = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))
    date_to = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))
    min_cost = forms.FloatField(required=False, widget=forms.NumberInput(attrs={'placeholder': 'Min Cost', 'class': 'form-control'}))
    max_cost = forms.FloatField(required=False, widget=forms.NumberInput(attrs={'placeholder': 'Max Cost', 'class': 'form-control'}))



class AboutForm(forms.ModelForm):
    class Meta:
        model = about
        fields = ['priceforKM', 'Percent']
        labels = {
            'priceforKM': 'Price per Kilometer',
            'Percent': 'Percentage (%)'
        }
        widgets = {
            'priceforKM': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter price per KM',
                'step': '0.01',
                'min': '0',
                'id': 'priceInput'
            }),
            'Percent': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter percentage',
                'step': '0.1',
                'min': '0',
                'max': '100',
                'id': 'percentInput'
            }),
        }
    
    def clean_priceforKM(self):
        price = self.cleaned_data.get('priceforKM')
        if price is None:
            raise forms.ValidationError("Price is required")
        if price < 0:
            raise forms.ValidationError("Price cannot be negative")
        return price
    
    def clean_Percent(self):
        percent = self.cleaned_data.get('Percent')
        if percent is None:
            raise forms.ValidationError("Percentage is required")
        if percent < 0 or percent > 100:
            raise forms.ValidationError("Percentage must be between 0 and 100")
        return percent

from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'is_admin')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Username'})
        self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Email'})
        self.fields['first_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'First Name'})
        self.fields['last_name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Last Name'})
        self.fields['is_admin'].widget.attrs.update({'class': 'form-check-input'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})

class CustomUserChangeForm(UserChangeForm):
    password = None  # Remove password field from change form
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'is_admin', 'is_active')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control'})
        self.fields['email'].widget.attrs.update({'class': 'form-control'})
        self.fields['first_name'].widget.attrs.update({'class': 'form-control'})
        self.fields['last_name'].widget.attrs.update({'class': 'form-control'})
        self.fields['is_admin'].widget.attrs.update({'class': 'form-check-input'})
        self.fields['is_active'].widget.attrs.update({'class': 'form-check-input'})

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'readonly': 'readonly'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }


class EquipmenttypeForm(forms.ModelForm):
    class Meta:
        model = Equipmenttype
        fields = ['name', 'Unite', 'Counttype']
        labels = {
            'name': 'اسم نوع قطع الغيار',
            'Unite': 'الوحدة',
            'Counttype': 'نوع الحساب'
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'أدخل اسم نوع قطع الغيار (مثال: حفار، رافعة، شيول)',
                'class': 'form-control'
            }),
            'Unite': forms.TextInput(attrs={
                'placeholder': 'أدخل وحدة القياس (مثال: ساعة، كيلومتر، طن)',
                'class': 'form-control'
            }),
            'Counttype': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        error_messages = {
            'name': {
                'required': 'حقل اسم نوع قطع الغيار مطلوب',
                'max_length': 'يجب أن لا يتجاوز الاسم 20 حرفًا',
            },
            'Unite': {
                'required': 'حقل الوحدة مطلوب',
                'max_length': 'يجب أن لا تتجاوز الوحدة 20 حرفًا',
            },
        }
    
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            # Check if equipment type name already exists (excluding current instance if editing)
            if self.instance.pk:
                if Equipmenttype.objects.exclude(pk=self.instance.pk).filter(name__iexact=name).exists():
                    raise forms.ValidationError("يوجد نوع قطع الغيار بهذا الاسم بالفعل.")
            else:
                if Equipmenttype.objects.filter(name__iexact=name).exists():
                    raise forms.ValidationError("يوجد نوع قطع الغيار بهذا الاسم بالفعل.")
            
            # Additional validation: name should not be only numbers or special characters
            if not any(c.isalpha() for c in name):
                raise forms.ValidationError("يجب أن يحتوي الاسم على أحرف على الأقل.")
        
        return name
    
    def clean_Unite(self):
        unite = self.cleaned_data.get('Unite')
        if unite:
            # Validate that unit is not just numbers
            if unite.isdigit():
                raise forms.ValidationError("الوحدة يجب أن تحتوي على أحرف وليس أرقام فقط.")
        return unite
    
    def clean(self):
        cleaned_data = super().clean()
        name = cleaned_data.get('name')
        unite = cleaned_data.get('Unite')
        
        # You can add cross-field validation here if needed
        if name and unite:
            # Example: Check if name and unit together create a duplicate
            if self.instance.pk:
                if Equipmenttype.objects.exclude(pk=self.instance.pk).filter(
                    name__iexact=name, 
                    Unite__iexact=unite
                ).exists():
                    raise forms.ValidationError("يوجد نوع قطع الغيار بنفس الاسم والوحدة بالفعل.")
        
        return cleaned_data

class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ['name', 'model', 'type', 'CounttoNotif', 'CounttoChange']
        labels = {
            'name': 'اسم قطع الغيار',
            'model': 'الموديل',
            'type': 'نوع قطع الغيار',
            'CounttoNotif': 'المدة للتنبيه',
            'CounttoChange': 'المدة للتغيير'
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'أدخل اسم قطع الغيار',
                'class': 'form-control'
            }),
            'model': forms.TextInput(attrs={
                'placeholder': 'أدخل الموديل',
                'class': 'form-control'
            }),
            'type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'CounttoNotif': forms.NumberInput(attrs={
                'placeholder': 'أدخل  المدة للتنبيه',
                'class': 'form-control',
                'min': '0'
            }),
            'CounttoChange': forms.NumberInput(attrs={
                'placeholder': 'أدخل  المدة للتغيير',
                'class': 'form-control',
                'min': '0'
            }),
        }
        error_messages = {
            'name': {
                'required': 'حقل اسم قطع الغيار مطلوب',
                'max_length': 'يجب أن لا يتجاوز الاسم 20 حرفًا',
            },
            'model': {
                'required': 'حقل الموديل مطلوب',
                'max_length': 'يجب أن لا يتجاوز الموديل 20 حرفًا',
            },
            'type': {
                'required': 'يجب اختيار نوع قطع الغيار',
            },
        }
    
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            # التحقق من وجود اسم مشابه (مع تجاهل الحالة الحالية في حالة التعديل)
            if self.instance.pk:
                if Equipment.objects.exclude(pk=self.instance.pk).filter(name__iexact=name).exists():
                    raise forms.ValidationError("يوجد قطع الغيار بهذا الاسم بالفعل.")
            else:
                if Equipment.objects.filter(name__iexact=name).exists():
                    raise forms.ValidationError("يوجد قطع الغيار بهذا الاسم بالفعل.")
        return name
    
    def clean(self):
        cleaned_data = super().clean()
        count_to_notif = cleaned_data.get('CounttoNotif')
        count_to_change = cleaned_data.get('CounttoChange')
        
        # التحقق من أن عدد التغيير أكبر من عدد التنبيه
        if count_to_notif and count_to_change:
            if count_to_change <= count_to_notif:
                raise forms.ValidationError("مدة التغيير يجب أن يكون أكبر من عدد التنبيه")
        
        return cleaned_data


class PartCarForm(forms.ModelForm):
    class Meta:
        model = partCar
        fields = ['name']
        labels = {
            'name': 'اسم القطعة',
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'أدخل اسم القطعة (مثال: فلتر زيت - فرامل - إطارات)',
                'class': 'form-control',
                'autofocus': True
            }),
        }
        error_messages = {
            'name': {
                'required': 'حقل اسم القطعة مطلوب',
                'max_length': 'يجب أن لا يتجاوز اسم القطعة 20 حرفًا',
                'unique': 'هذا الاسم موجود بالفعل'
            },
        }
    
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            # تنظيف النص من المسافات الزائدة
            name = ' '.join(name.split())
            
            # التحقق من وجود اسم مشابه (مع تجاهل الحالة الحالية في حالة التعديل)
            if self.instance.pk:
                if partCar.objects.exclude(pk=self.instance.pk).filter(name__iexact=name).exists():
                    raise forms.ValidationError("يوجد قطعة بهذا الاسم بالفعل. الرجاء استخدام اسم مختلف.")
            else:
                if partCar.objects.filter(name__iexact=name).exists():
                    raise forms.ValidationError("يوجد قطعة بهذا الاسم بالفعل. الرجاء استخدام اسم مختلف.")
            
            # التحقق من أن الاسم يحتوي على أحرف على الأقل
            if not any(c.isalpha() for c in name):
                raise forms.ValidationError("يجب أن يحتوي اسم القطعة على أحرف على الأقل.")
            
            # التحقق من طول الاسم بعد التنظيف
            if len(name) < 2:
                raise forms.ValidationError("اسم القطعة قصير جداً. يجب أن يكون على الأقل حرفين.")
        
        return name


class MaintenanceForm(forms.ModelForm):
    class Meta:
        model = Maintenance
        fields = ['Car', 'Equipment', 'partCar', 'date']
        labels = {
            'Car': 'السيارة',
            'Equipment': 'قطع الغيار',
            'partCar': 'قطعة الغيار',
            'date': 'تاريخ ووقت الصيانة',
        }
        widgets = {
            'Car': forms.Select(attrs={
                'class': 'form-control select2',
                'id': 'id_car'
            }),
            'Equipment': forms.Select(attrs={
                'class': 'form-control select2',
                'id': 'id_equipment'
            }),
            'partCar': forms.Select(attrs={
                'class': 'form-control select2',
                'id': 'id_partcar'
            }),
            'date': forms.DateTimeInput(attrs={  # تغيير إلى DateTimeInput
                'type': 'datetime-local',  # تغيير إلى datetime-local
                'class': 'form-control',
                'value': timezone.now().strftime('%Y-%m-%dT%H:%M')
            }),
        }
        error_messages = {
            'Car': {'required': 'يجب اختيار السيارة'},
            'Equipment': {'required': 'يجب اختيار قطع الغيار'},
            'partCar': {'required': 'يجب اختيار قطعة الغيار'},
            'date': {'required': 'يجب إدخال تاريخ ووقت الصيانة', 'invalid': 'تاريخ غير صالح'},
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # ترتيب الخيارات أبجدياً
        self.fields['Car'].queryset = Car.objects.all().order_by('IDCar')
        
        # تعديل queryset المعدات لتعرض فقط المتاحة (التي لها رصيد > 0)
        available_equipments = []
        for equipment in Equipment.objects.all().order_by('name'):
            if equipment.available_quantity > 0:
                available_equipments.append(equipment.id)
        
        self.fields['Equipment'].queryset = Equipment.objects.filter(
            id__in=available_equipments
        ).order_by('name')
        
        self.fields['partCar'].queryset = partCar.objects.all().order_by('name')
        
        # إضافة خيار فارغ
        self.fields['Car'].empty_label = "--------- اختر السيارة ---------"
        self.fields['Equipment'].empty_label = "--------- اختر قطع الغيار ---------"
        self.fields['partCar'].empty_label = "--------- اختر قطعة الغيار ---------"
        
        # إضافة help text للمعدة
        self.fields['Equipment'].help_text = "تظهر فقط قطع الغيار المتاحة (التي لها رصيد أكبر من صفر)"
        
        # تخصيص عرض الخيارات مع معلومات الرصيد
        self.fields['Equipment'].label_from_instance = lambda obj: f"{obj.name} - {obj.model} (متوفر: {obj.available_quantity})"
    
    def clean_Equipment(self):
        equipment = self.cleaned_data.get('Equipment')
        
        if equipment:
            if equipment.available_quantity <= 0:
                raise forms.ValidationError(
                    f'لا يمكن إضافة صيانة قطع الغيار "{equipment.name}" لأنها غير متاحة (الرصيد: {equipment.available_quantity})'
                )
            
            if equipment.total_purchased == 0:
                raise forms.ValidationError(
                    f'قطع الغيار "{equipment.name}" لم يتم شراؤها بعد. يجب إضافة طلب شراء مكتمل أولاً.'
                )
        
        return equipment
    
    def clean_date(self):
        date = self.cleaned_data.get('date')
        if date:
            now = timezone.now()
            
            # التحقق من أن التاريخ والوقت ليس في المستقبل
            if date > now:
                raise forms.ValidationError("لا يمكن إدخال تاريخ ووقت في المستقبل")
            
            # التحقق من أن التاريخ ليس قديماً جداً (أكثر من سنة)
            one_year_ago = now - timezone.timedelta(days=365)
            if date < one_year_ago:
                raise forms.ValidationError("التاريخ قديم جداً. يرجى التحقق من التاريخ")
            
            # تحذير إذا كان التاريخ من أمس أو قبل (اختياري)
            if date.date() < now.date():
                # يمكن إضافة رسالة تحذير
                pass
        
        return date
    
    def clean(self):
        cleaned_data = super().clean()
        car = cleaned_data.get('Car')
        equipment = cleaned_data.get('Equipment')
        part = cleaned_data.get('partCar')
        date = cleaned_data.get('date')
        
        if car and equipment and part and date:
            # التحقق من عدم تكرار نفس الصيانة في نفس اليوم (تجاهل الوقت)
            if Maintenance.objects.filter(
                Car=car,
                Equipment=equipment,
                partCar=part,
                date__date=date.date()  # مقارنة بالتاريخ فقط
            ).exists():
                if self.instance.pk:
                    if Maintenance.objects.exclude(pk=self.instance.pk).filter(
                        Car=car,
                        Equipment=equipment,
                        partCar=part,
                        date__date=date.date()
                    ).exists():
                        raise forms.ValidationError("يوجد سجل صيانة مماثل في نفس اليوم")
                else:
                    raise forms.ValidationError("يوجد سجل صيانة مماثل في نفس اليوم")
        
        return cleaned_data

from .models import Shop
import json

class ShopForm(forms.ModelForm):
    # حقل إضافي لإدخال أرقام الهواتف كنص
    phone_numbers_input = forms.CharField(
        label='أرقام الهاتف',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'أدخل أرقام الهاتف، كل رقم في سطر منفصل',
            'rows': 4,
            'dir': 'ltr'
        }),
        help_text='أدخل كل رقم هاتف في سطر منفصل'
    )

    class Meta:
        model = Shop
        fields = ['name', 'phone_numbers']
        labels = {
            'name': 'اسم المتجر',
            'phone_numbers': 'أرقام الهاتف',
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'أدخل اسم المتجر',
                'class': 'form-control',
                'autofocus': True
            }),
        }
        error_messages = {
            'name': {
                'required': 'حقل اسم المتجر مطلوب',
                'max_length': 'يجب أن لا يتجاوز اسم المتجر 20 حرفًا',
                'unique': 'هذا الاسم موجود بالفعل'
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # إذا كان هناك بيانات (تعديل)، نقوم بتحويل JSON إلى نص لعرضه في حقل phone_numbers_input
        if self.instance.pk and self.instance.phone_numbers:
            # تحويل قائمة الأرقام إلى نص (كل رقم في سطر)
            phone_text = '\n'.join([str(phone) for phone in self.instance.phone_numbers])
            self.fields['phone_numbers_input'].initial = phone_text
        
        # إخفاء الحقل الأصلي لأننا سنستخدم الحقل المخصص
        self.fields['phone_numbers'].widget = forms.HiddenInput()
        self.fields['phone_numbers'].required = False

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            # تنظيف النص من المسافات الزائدة
            name = ' '.join(name.split())
            
            # التحقق من وجود اسم مشابه (مع تجاهل الحالة الحالية في حالة التعديل)
            if self.instance.pk:
                if Shop.objects.exclude(pk=self.instance.pk).filter(name__iexact=name).exists():
                    raise forms.ValidationError("يوجد المتجر بهذا الاسم بالفعل. الرجاء استخدام اسم مختلف.")
            else:
                if Shop.objects.filter(name__iexact=name).exists():
                    raise forms.ValidationError("يوجد المتجر بهذا الاسم بالفعل. الرجاء استخدام اسم مختلف.")
            
            # التحقق من أن الاسم يحتوي على أحرف على الأقل
            if not any(c.isalpha() for c in name):
                raise forms.ValidationError("يجب أن يحتوي اسم المتجر على أحرف على الأقل.")
            
            # التحقق من طول الاسم بعد التنظيف
            if len(name) < 2:
                raise forms.ValidationError("اسم المتجر قصير جداً. يجب أن يكون على الأقل حرفين.")
        
        return name

    def clean_phone_numbers_input(self):
        phone_text = self.cleaned_data.get('phone_numbers_input', '')
        phone_numbers = []
        
        if phone_text:
            # تقسيم النص إلى أسطر وتنظيفها
            lines = phone_text.strip().split('\n')
            for line in lines:
                # تنظيف الرقم من المسافات الزائدة
                phone = line.strip()
                if phone:  # تجاهل الأسطر الفارغة
                    # التحقق من صحة رقم الهاتف (أرقام فقط وطول مناسب)
                    if not phone.isdigit():
                        raise forms.ValidationError(f'رقم الهاتف "{phone}" يجب أن يحتوي على أرقام فقط.')
                    
                    # التحقق من طول الرقم (بين 7 و 15 رقم)
                    if len(phone) < 7 or len(phone) > 15:
                        raise forms.ValidationError(f'رقم الهاتف "{phone}" يجب أن يكون بين 7 و 15 رقم.')
                    
                    # إضافة الرقم إلى القائمة إذا لم يكن مكرراً
                    if phone not in phone_numbers:
                        phone_numbers.append(phone)
                    else:
                        raise forms.ValidationError(f'رقم الهاتف "{phone}" مكرر. يرجى إزالة التكرار.')
        
        return phone_numbers

    def clean(self):
        cleaned_data = super().clean()
        
        # التحقق من وجود رقم هاتف واحد على الأقل
        phone_numbers = cleaned_data.get('phone_numbers_input', [])
        if not phone_numbers:
            raise forms.ValidationError("يجب إدخال رقم هاتف واحد على الأقل.")
        
        # تعيين قائمة الأرقام في حقل phone_numbers
        cleaned_data['phone_numbers'] = phone_numbers
        
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        # تخزين قائمة الأرقام في JSONField
        instance.phone_numbers = self.cleaned_data['phone_numbers_input']
        
        if commit:
            instance.save()
        return instance

# forms.py - أضف هذا الكود
from django import forms
from .models import OrderBuy, Shop, Equipment
from django.utils import timezone
class OrderBuyForm(forms.ModelForm):
    class Meta:
        model = OrderBuy
        fields = ['shop', 'equipment', 'state', 'price', 'date', 'count']
        labels = {
            'shop': 'المتجر',
            'equipment': 'قطع الغيار',
            'state': 'حالة الطلب',
            'price': 'السعر',
            'date': 'تاريخ الطلب',
            'count': 'العدد',
        }
        widgets = {
            'shop': forms.Select(attrs={
                'class': 'form-control select2',
                'id': 'id_shop'
            }),
            'equipment': forms.Select(attrs={
                'class': 'form-control select2',
                'id': 'id_equipment'
            }),
            'state': forms.Select(attrs={
                'class': 'form-control'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'أدخل السعر',
                'step': '0.01',
                'min': '0'
            }),
            'count': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'أدخل العدد',
                'min': '1',
                'value': 1
            }),
            'date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'value': timezone.now().strftime('%Y-%m-%d')
            }),
        }
        error_messages = {
            'shop': {
                'required': 'يجب اختيار المتجر',
            },
            'equipment': {
                'required': 'يجب اختيار قطع الغيار',
            },
            'price': {
                'required': 'يجب إدخال السعر',
                'invalid': 'الرجاء إدخال رقم صحيح',
            },
            'count': {
                'required': 'يجب إدخال العدد',
                'invalid': 'الرجاء إدخال عدد صحيح',
                'min_value': 'يجب أن يكون العدد 1 على الأقل',
            },
            'date': {
                'required': 'يجب إدخال تاريخ الطلب',
                'invalid': 'تاريخ غير صالح',
            },
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # ترتيب الخيارات
        self.fields['shop'].queryset = Shop.objects.all().order_by('name')
        self.fields['equipment'].queryset = Equipment.objects.all().order_by('name')
        
        # إضافة خيار فارغ
        self.fields['shop'].empty_label = "--------- اختر المتجر ---------"
        self.fields['equipment'].empty_label = "--------- اختر قطع الغيار ---------"
        
        # تخصيص عرض الخيارات مع معلومات الرصيد
        def equipment_label(obj):
            return f"{obj.name} - {obj.model} (المتوفر: {obj.available_quantity})"
        
        self.fields['equipment'].label_from_instance = equipment_label
        
        # إضافة help text
        self.fields['equipment'].help_text = "يظهر الرصيد المتاح بين قوسين"
    
    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None:
            if price <= 0:
                raise forms.ValidationError("يجب أن يكون السعر أكبر من صفر")
            if price > 999999999:
                raise forms.ValidationError("السعر كبير جداً")
        return price
    
    def clean_count(self):
        count = self.cleaned_data.get('count')
        if count is not None:
            if count <= 0:
                raise forms.ValidationError("يجب أن يكون العدد 1 على الأقل")
            if count > 9999:
                raise forms.ValidationError("العدد كبير جداً")
        return count
    
    def clean_date(self):
        date = self.cleaned_data.get('date')
        if date:
            one_year_from_now = timezone.now().date() + timezone.timedelta(days=365)
            if date > one_year_from_now:
                raise forms.ValidationError("لا يمكن إدخال تاريخ بعيد في المستقبل")
        return date
    
    def clean(self):
        cleaned_data = super().clean()
        shop = cleaned_data.get('shop')
        equipment = cleaned_data.get('equipment')
        date = cleaned_data.get('date')
        
        # التحقق من عدم تكرار نفس الطلب في نفس اليوم
        if shop and equipment and date:
            if OrderBuy.objects.filter(
                shop=shop,
                equipment=equipment,
                date=date
            ).exists():
                if self.instance.pk:
                    if OrderBuy.objects.exclude(pk=self.instance.pk).filter(
                        shop=shop,
                        equipment=equipment,
                        date=date
                    ).exists():
                        raise forms.ValidationError("يوجد طلب شراء لنفس المتجر قطع الغيار في نفس التاريخ")
                else:
                    raise forms.ValidationError("يوجد طلب شراء لنفس المتجر قطع الغيار في نفس التاريخ")
        
        return cleaned_data