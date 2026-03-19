# urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-logout/', views.admin_logout, name='admin_logout'),
        path('Company/', views.company_list, name='company_list'),
    path('Company/create/', views.company_create, name='company_create'),
    path('Company/<int:pk>/', views.company_detail, name='company_detail'),
    path('Company/<int:pk>/update/', views.company_update, name='company_update'),
    path('Company/<int:pk>/delete/', views.company_delete, name='company_delete'),
        path('Driver/', views.driver_list, name='driver_list'),
    path('Driver/create/', views.driver_create, name='driver_create'),
    path('Driver/<int:pk>/', views.driver_detail, name='driver_detail'),
    path('Driver/<int:pk>/update/', views.driver_update, name='driver_update'),
    path('Driver/<int:pk>/delete/', views.driver_delete, name='driver_delete'),
        path('Car/', views.car_list, name='car_list'),
    path('Car/create/', views.car_create, name='car_create'),
    path('Car/<int:pk>/', views.car_detail, name='car_detail'),
    path('Car/<int:pk>/update/', views.car_update, name='car_update'),
    path('Car/<int:pk>/delete/', views.car_delete, name='car_delete'),
    path('Car/<int:pk>/assign-driver/', views.assign_driver, name='assign_driver'),
        path('City/', views.city_list, name='city_list'),
    path('City/create/', views.city_create, name='city_create'),
    path('City/<int:pk>/', views.city_detail, name='city_detail'),
    path('City/<int:pk>/update/', views.city_update, name='city_update'),
    path('City/<int:pk>/delete/', views.city_delete, name='city_delete'),
        path('waybill/', views.waybill_list, name='waybill_list'),
    path('waybill/create/', views.waybill_create, name='waybill_create'),
    path('waybill/<int:pk>/', views.waybill_detail, name='waybill_detail'),
    path('waybill/<int:pk>/update/', views.waybill_update, name='waybill_update'),
    path('waybill/<int:pk>/delete/', views.waybill_delete, name='waybill_delete'),
  
    path('waybill/statistics/', views.waybill_statistics, name='waybill_statistics'),
  
    path('waybill/<int:pk>/print-preview/', views.waybill_print_preview, name='waybill_print_preview'),

 path('waybill/<int:pk>/print-preview2/', views.waybill_print_preview2, name='waybill_print_preview2'),

 path('waybill/<int:pk>/print-preview3/', views.waybill_print_preview3, name='waybill_print_preview3'),


        path('waybillout/', views.waybill_out_list, name='waybill_out_list'),
    path('waybillout/create/', views.waybill_out_create, name='waybill_out_create'),
    
    # Detail, Update, Delete
    path('waybillout/<int:pk>/', views.waybill_out_detail, name='waybill_out_detail'),
    path('waybillout/<int:pk>/update/', views.waybill_out_update, name='waybill_out_update'),
    path('waybillout/<int:pk>/delete/', views.waybill_out_delete, name='waybill_out_delete'),
    
    # Statistics and Reports
    path('waybillout/statistics/', views.waybill_out_statistics, name='waybill_out_statistics'),
     path('waybillout/<int:pk>/print-preview/', views.waybill_out_print_preview, name='waybill_out_print_preview'),

         path('about/edit/', views.about_edit, name='about_edit'),

        path('User/', views.user_list, name='user_list'),
    path('User/create/', views.user_create, name='user_create'),
    path('User/<int:pk>/', views.user_detail, name='user_detail'),
    path('User/<int:pk>/update/', views.user_update, name='user_update'),
    path('User/<int:pk>/delete/', views.user_delete, name='user_delete'),
    
    # User Status Toggles (Admin)
    path('User/<int:pk>/toggle-active/', views.user_toggle_active, name='user_toggle_active'),
    path('User/<int:pk>/toggle-admin/', views.user_toggle_admin, name='user_toggle_admin'),
    
    # User Profile (Self)
    path('profile/', views.user_profile, name='user_profile'),
    path('profile/change-password/', views.user_change_password, name='user_change_password'),

    path('equipment-types/', views.equipmenttype_list, name='equipmenttype_list'),
        path('equipment-types/<int:pk>/', views.equipmenttype_detail, name='equipmenttype_detail'),
    path('equipment-types/create/', views.equipmenttype_create, name='equipmenttype_create'),
    path('equipment-types/<int:pk>/update/', views.equipmenttype_update, name='equipmenttype_update'),
    path('equipment-types/<int:pk>/delete/', views.equipmenttype_delete, name='equipmenttype_delete'),

        path('equipment/', views.equipment_list, name='equipment_list'),
    path('equipment/create/', views.equipment_create, name='equipment_create'),
    path('equipment/<int:pk>/', views.equipment_detail, name='equipment_detail'),
    path('equipment/<int:pk>/update/', views.equipment_update, name='equipment_update'),
    path('equipment/<int:pk>/delete/', views.equipment_delete, name='equipment_delete'),

        path('parts/', views.partcar_list, name='partcar_list'),
    path('parts/create/', views.partcar_create, name='partcar_create'),
    path('parts/<int:pk>/', views.partcar_detail, name='partcar_detail'),
    path('parts/<int:pk>/update/', views.partcar_update, name='partcar_update'),
    path('parts/<int:pk>/delete/', views.partcar_delete, name='partcar_delete'),
    path('parts/bulk-delete/', views.partcar_bulk_delete, name='partcar_bulk_delete'),
  

      path('maintenance/', views.maintenance_list, name='maintenance_list'),
    path('maintenance/create/', views.maintenance_create, name='maintenance_create'),
    path('maintenance/<int:pk>/', views.maintenance_detail, name='maintenance_detail'),
    path('maintenance/<int:pk>/update/', views.maintenance_update, name='maintenance_update'),
    path('maintenance/<int:pk>/delete/', views.maintenance_delete, name='maintenance_delete'),
    path('maintenance/by-car/<int:car_id>/', views.maintenance_by_car, name='maintenance_by_car'),
    path('maintenance/by-part/<int:part_id>/', views.maintenance_by_part, name='maintenance_by_part'),
    path('maintenance/report/', views.maintenance_report, name='maintenance_report'),



      path('shops/', views.shop_list, name='shop_list'),
    path('shops/create/', views.shop_create, name='shop_create'),
    path('shops/<int:pk>/', views.shop_detail, name='shop_detail'),
    path('shops/<int:pk>/update/', views.shop_update, name='shop_update'),
    path('shops/<int:pk>/delete/', views.shop_delete, name='shop_delete'),
    path('shops/bulk-delete/', views.shop_bulk_delete, name='shop_bulk_delete'),
    path('shops/<int:pk>/export-phones/', views.shop_export_phones, name='shop_export_phones'),


        path('orders/', views.orderbuy_list, name='orderbuy_list'),
    path('orders/create/', views.orderbuy_create, name='orderbuy_create'),
    path('orders/<int:pk>/', views.orderbuy_detail, name='orderbuy_detail'),
    path('orders/<int:pk>/update/', views.orderbuy_update, name='orderbuy_update'),
    path('orders/<int:pk>/delete/', views.orderbuy_delete, name='orderbuy_delete'),
    path('orders/by-shop/<int:shop_id>/', views.orderbuy_by_shop, name='orderbuy_by_shop'),
    path('orders/report/', views.orderbuy_report, name='orderbuy_report'),

       path('company/dashboard/', views.company_dashboard, name='company_dashboard'),
    path('company/waybills/', views.company_waybills, name='company_waybills'),
    path('company/waybills/out/', views.company_waybills_out, name='company_waybills_out'),
    path('company/waybills/<int:pk>/', views.company_waybill_detail, name='company_waybill_detail'),
    path('company/waybills/out/<int:pk>/', views.company_waybill_out_detail, name='company_waybill_out_detail'),
    path('company/reports/', views.company_reports, name='company_reports'),
    path('company/logout/', views.company_logout, name='company_logout'),
    path('company/login/', views.company_login, name='company_login'),

        path('reminder/', views.maintenance_reminder, name='maintenance_reminder'),
    path('update/<int:pk>/', views.update_maintenance, name='update_maintenance'),

        path('car/<int:car_id>/maintenance/', views.car_maintenance_detail, name='car_maintenance_detail'),
    path('car/<int:car_id>/equipment-cost/', views.car_equipment_cost, name='car_equipment_cost'),

    
    path('equipment/inventory/', views.equipment_inventory, name='equipment_inventory'),
    path('equipment/<int:equipment_id>/purchases/', views.equipment_purchases_detail, name='equipment_purchases_detail'),
]