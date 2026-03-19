from django.db import models
from django.contrib.auth.models import User,AbstractUser
from django_resized import ResizedImageField
from django.db.models import Sum 
import os
def upload_to(inst,filename):
      base_path="profile"
      safe_filename=str(filename)
      final_path=os.path.join(base_path,safe_filename)
      return final_path

class User(AbstractUser):
    is_admin = models.BooleanField(default=False)  # Add this to identify admin users
    # Add any additional fields you need
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
class Company(models.Model):
      User=models.OneToOneField(
        User, 
        on_delete=models.CASCADE,
        related_name='company',
        verbose_name="المستخدم"
    )
      name = models.CharField(max_length=300)
      phone=models.CharField(max_length=40)
    
      def __str__(self):
        return self.name

class Driver(models.Model):
    fullname = models.CharField(max_length=500) 
    idNumber= models.CharField(max_length=100)
    Nationality = models.CharField(max_length=100)
    phone=models.CharField(max_length=40)
    def __str__(self):
        return self.fullname
class Car(models.Model):
    kind=models.CharField(max_length=30)
    IDCar=models.CharField(max_length=30)
    hisdriver=models.ForeignKey(Driver, on_delete=models.CASCADE, related_name='driver_Car',null=True,blank=True)

class City(models.Model):
    name = models.CharField(max_length=500) 
    latitude = models.FloatField(blank=True, null=True)   # خط العرض
    longitude = models.FloatField(blank=True, null=True)  # خط الطول
    
    def __str__(self):
        return self.name
class TruckWayBill(models.Model):
    SalesOrder = models.CharField(max_length=50) 
    SalesOffice = models.CharField(max_length=50) 
    fromCity=models.ForeignKey(City, on_delete=models.CASCADE, related_name='Cityfrom')
    toCity=models.ForeignKey(City, on_delete=models.CASCADE, related_name='Cityto')
    Comapny=models.ForeignKey(Company, on_delete=models.CASCADE, related_name='HisCompany')
    Driver=models.ForeignKey(Driver, on_delete=models.CASCADE, related_name='HisDriver')
    car = models.ForeignKey(
        'Car',
        on_delete=models.CASCADE,
        related_name='waybills',
        null=True,   # للتوافق مع البيانات القديمة
        blank=True,
        help_text="تعبأ تلقائياً بناءً على السائق"
    )    
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='HisCreator')
    DistanceKM=models.PositiveIntegerField(default=0)
    Cost=models.FloatField()
    DeliveryNots=models.TextField(blank=True)
    AdditionalService=models.TextField(blank=True)
    def save(self, *args, **kwargs):
        # إذا لم يتم تحديد السيارة، نحاول جلبها من السائق
        if not self.car and self.Driver:
            # نفترض أن السائق لديه سيارة واحدة فقط. إذا كان لديه أكثر من واحدة، يمكن أخذ أول سيارة أو الأحدث.
            # يمكن تغيير المنطق حسب الحاجة.
            car = Car.objects.filter(hisdriver=self.Driver).first()
            if car:
                self.car = car
        super().save(*args, **kwargs)

class TruckWayBillOut(models.Model):
    SalesOrder = models.CharField(max_length=50) 
    SalesOffice = models.CharField(max_length=50) 
    fromCity=models.ForeignKey(City, on_delete=models.CASCADE, related_name='CityfromOut')
    toCity=models.ForeignKey(City, on_delete=models.CASCADE, related_name='CitytoOut')
    Comapny=models.ForeignKey(Company, on_delete=models.CASCADE, related_name='HisCompanyOut')
    fullnameDriver = models.CharField(max_length=500) 
    idNumberDriver= models.CharField(max_length=100)
    NationalityDriver = models.CharField(max_length=100)
    phoneDriver=models.CharField(max_length=40)
    kindCar=models.CharField(max_length=30)
    IDCar=models.CharField(max_length=30)
    
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='HisCreatorOut')
    DistanceKM=models.PositiveIntegerField(default=0)
    Cost=models.FloatField()
    DeliveryNots=models.TextField(blank=True)
    AdditionalService=models.TextField(blank=True)

class about(models.Model):
    priceforKM=models.FloatField()
    Percent=models.FloatField()
    class Meta:
        verbose_name = "About Setting"
        verbose_name_plural = "About Settings"
    
    def __str__(self):
        return f"Price per KM: {self.priceforKM} | Percent: {self.Percent}%"

class Equipmenttype(models.Model):
    STATUS = (
        ('Time', 'Time'),
        ('distance', 'distance'),
    )
    name = models.CharField(max_length=20)
    Unite = models.CharField(max_length=20)
    Counttype = models.CharField(max_length=30, choices=STATUS, default='Time')
    def __str__(self):
        return self.name    
class Equipment(models.Model):
    name = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    type = models.ForeignKey(Equipmenttype, on_delete=models.CASCADE, related_name='HisEquipmenttype')
    CounttoNotif = models.PositiveIntegerField(default=0)
    CounttoChange = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.name} - {self.model}"

    @property
    def last_purchase_price(self):
        """آخر سعر شراء مكتمل لهذه المعدة"""
        last_order = self.orders.filter(
            state='Complate'
        ).order_by('-date', '-id').first()
        
        if last_order:
            return last_order.price
        return 0
    
    @property
    def last_purchase_date(self):
        """تاريخ آخر عملية شراء مكتملة"""
        last_order = self.orders.filter(
            state='Complate'
        ).order_by('-date', '-id').first()
        
        if last_order:
            return last_order.date
        return None
    
    @property
    def total_purchased(self):
        """إجمالي عدد القطع المشتراة من طلبات الشراء المكتملة"""
        total = self.orders.filter(
            state='Complate'
        ).aggregate(total=Sum('count'))['total'] or 0
        return total
    
    @property
    def total_purchase_cost(self):
        """إجمالي تكلفة الشراء (السعر × الكمية)"""
        total = self.orders.filter(
            state='Complate'
        ).aggregate(
            total=Sum(F('price') * F('count'))
        )['total'] or 0
        return total
    
    @property
    def avg_purchase_price(self):
        """متوسط سعر الشراء"""
        total_qty = self.total_purchased
        if total_qty > 0:
            return self.total_purchase_cost / total_qty
        return 0
            

    
    @property
    def total_maintenance(self):
        """إجمالي عدد القطع التي دخلت الصيانة"""
        # هنا نفترض أن كل سجل صيانة يمثل قطعة واحدة
        # إذا كان لديك طريقة مختلفة للحساب، عدل حسب الحاجة
        total = self.HisEquipment.count()  # عدد سجلات الصيانة لهذه المعدة
        return total
    
    @property
    def available_quantity(self):
        """العدد المتاح = المشتراة - التي دخلت الصيانة"""
        return self.total_purchased - self.total_maintenance
    
    @property
    def is_available(self):
        """هل هناك قطع متاحة؟"""
        return self.available_quantity > 0
    
    @property
    def low_stock(self):
        """تحذير عند انخفاض المخزون (أقل من 3 قطع)"""
        return 0 < self.available_quantity <= 3
    
    def update_purchased_status(self):
        """تحديث حالة الشراء بناءً على وجود طلبات شراء مكتملة"""
        self.is_purchased = self.total_purchased > 0
        self.save()
    
    class Meta:
        verbose_name = 'معدة'
        verbose_name_plural = 'المعدات'

class partCar(models.Model):
    name=models.CharField(max_length=20,unique=True)    

class Maintenance(models.Model):
    Car =models.ForeignKey(Car, on_delete=models.CASCADE, related_name='HisCar')
    Equipment =models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='HisEquipment')
    partCar=models.ForeignKey(partCar, on_delete=models.CASCADE, related_name='HispartCar')
    date = models.DateTimeField()
    datepross=models.DateField(null=True,blank=True,default=None)

    def __str__(self):
        return f"{self.Car} - {self.Equipment} - {self.date}"
class Shop(models.Model):
    name = models.CharField(max_length=20, unique=True)  # Made unique (مميز)
    phone_numbers = models.JSONField(default=list)  # JSON field for phone numbers

    def __str__(self):
        return self.name


# models.py - الكود الصحيح للموديل

class OrderBuy(models.Model):
    STATUS = (
        ('Cancel', 'ملغي'),
        ('Pending', 'قيد الانتظار'),
        ('Complate', 'مكتمل'),
    )
    
    shop = models.ForeignKey('Shop', on_delete=models.CASCADE, related_name='orders')
    equipment = models.ForeignKey('Equipment', on_delete=models.CASCADE, related_name='orders')
    state = models.CharField(max_length=30, choices=STATUS, default='Pending', verbose_name='الحالة')
    price = models.FloatField(verbose_name='السعر')
    count=models.PositiveIntegerField(default=1)
    date = models.DateField(verbose_name='التاريخ')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"طلب #{self.id} - {self.shop.name} - {self.equipment.name}"
    
    class Meta:
        ordering = ['-date', '-id']
        verbose_name = 'طلب شراء'
        verbose_name_plural = 'طلبات الشراء'
        