{'name': "Real Estate",
 'author': "Eng Karim Shawky",
 'category': "",
 'version': "18.0.0.1.0",
 'depends': [
     'base', 'contacts', 'account', 'mail'
 ],
 'data': [
     'security/security.xml',
     'security/ir.model.access.csv',
     'views/base_menu.xml',
     'views/estate_property_views.xml',
     'views/estate_property_type_views.xml',
     'views/estate_property_image_view.xml',
     'views/estate_property_feature_views.xml',
     'views/estate_property_offer_views.xml',
     'views/estate_property_viewing_view.xml',
     'views/estate_property_tag_views.xml',
     'views/estate_property_rental_views.xml',
     'views/estate_property_rental_payment_views.xml',
     'views/estate_property_maintenance_views.xml',
     'views/report_views.xml',
     'wizards/estate_property_viewing_reschdule_views.xml',
     'wizards/estate_property_rental_renewal_wizard_view.xml',
     'wizards/estate_property_status_wizard_views.xml',
     'data/sequence.xml',
     'data/cron.xml',
     'data/mail_template.xml'
 ],
 'assets': {
 }
    ,
 'license': 'LGPL-3',
 'application': True,
 }
