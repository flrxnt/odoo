# -*- coding: utf-8 -*-
{
    'name': 'Gestion Parc Automobile',
    'version': '16.0.1.0.0',
    'category': 'Fleet',
    'summary': 'Gestion centralisée du parc automobile',
    'description': """
Gestion Parc Automobile
=======================
Module complet de gestion du parc automobile :
- Gestion des véhicules avec historique complet
- Gestion des chauffeurs et informations administratives
- Gestion des affectations véhicules/chauffeurs/services
- Gestion des entretiens préventifs et curatifs
- Gestion des fournisseurs et garages partenaires
- Gestion des consommations de carburant
- Gestion des assurances et échéances
- Gestion des visites techniques et renouvellements
- Gestion des sinistres et incidents
- Suivi des coûts d'exploitation par véhicule
- Tableaux de bord et indicateurs de performance
- Notifications automatiques des échéances
- Rapports PDF et exports de données
    """,
    'author': 'M2 Génie Logiciel',
    'website': 'https://www.example.com',
    'depends': ['base', 'mail', 'web'],
    'data': [
        'security/security_groups.xml',
        'security/ir.model.access.csv',
        'data/sequences.xml',
        'views/vehicle_category_views.xml',
        'views/direction_views.xml',
        'views/supplier_views.xml',
        'views/vehicle_views.xml',
        'views/driver_views.xml',
        'views/assignment_views.xml',
        'views/maintenance_views.xml',
        'views/fuel_consumption_views.xml',
        'views/insurance_views.xml',
        'views/technical_visit_views.xml',
        'views/accident_views.xml',
        'views/exploitation_cost_views.xml',
        'views/dashboard_views.xml',
        'views/menu_views.xml',
        'reports/report_vehicle.xml',
        'reports/report_maintenance.xml',
        'reports/report_insurance.xml',
        'reports/report_exploitation_cost.xml',
        'data/automated_actions.xml',
    ],
    'demo': [
        'data/demo_data.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'assets': {
        'web.assets_backend': [
            'gestion_parc_automobile/static/src/css/parc.css',
        ],
    },
}
