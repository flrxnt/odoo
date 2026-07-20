# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class ParcReportWizard(models.TransientModel):
    """Assistant de génération de rapports de coûts d'exploitation."""
    _name = 'parc.report.wizard'
    _description = "Assistant Rapport Coûts d'Exploitation"

    vehicule_ids = fields.Many2many(
        'parc.vehicule', string='Véhicules',
        help='Laisser vide pour inclure tous les véhicules.',
    )
    date_debut = fields.Date(
        string='Date de Début', required=True,
        default=lambda self: fields.Date.today().replace(day=1),
    )
    date_fin = fields.Date(
        string='Date de Fin', required=True,
        default=fields.Date.today,
    )
    type_rapport = fields.Selection(
        [
            ('cout_exploitation', "Coûts d'Exploitation"),
            ('entretiens', 'Entretiens'),
            ('consommations', 'Consommations Carburant'),
            ('assurances', 'Assurances'),
            ('sinistres', 'Sinistres'),
        ],
        string='Type de Rapport', required=True,
        default='cout_exploitation',
    )

    def action_imprimer(self):
        """Lance l'impression du rapport sélectionné."""
        self.ensure_one()
        domain = []
        if self.vehicule_ids:
            domain.append(('vehicule_id', 'in', self.vehicule_ids.ids))

        report_map = {
            'cout_exploitation': (
                'parc.cout.exploitation',
                'gestion_parc_automobile.action_report_cout_exploitation',
            ),
            'entretiens': (
                'parc.entretien',
                'gestion_parc_automobile.action_report_entretien',
            ),
            'consommations': (
                'parc.consommation',
                'gestion_parc_automobile.action_report_vehicule',
            ),
            'assurances': (
                'parc.assurance',
                'gestion_parc_automobile.action_report_assurance',
            ),
            'sinistres': (
                'parc.sinistre',
                'gestion_parc_automobile.action_report_vehicule',
            ),
        }

        model_name, report_action_id = report_map.get(
            self.type_rapport,
            ('parc.cout.exploitation',
             'gestion_parc_automobile.action_report_cout_exploitation'),
        )

        records = self.env[model_name].search(domain)
        if not records:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Aucun résultat'),
                    'message': _(
                        'Aucun enregistrement trouvé pour les critères sélectionnés.'
                    ),
                    'type': 'warning',
                },
            }

        return self.env.ref(report_action_id).report_action(records)
