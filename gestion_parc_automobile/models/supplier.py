# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ParcFournisseur(models.Model):
    _name = 'parc.fournisseur'
    _description = 'Fournisseur / Garage Partenaire'
    _order = 'name'

    name = fields.Char(string='Raison Sociale', required=True)
    reference = fields.Char(
        string='Référence', copy=False, readonly=True, default='/'
    )
    type_fournisseur = fields.Selection(
        [
            ('garage', 'Garage / Atelier'),
            ('assureur', 'Compagnie d\'Assurance'),
            ('carburant', 'Fournisseur Carburant'),
            ('autre', 'Autre'),
        ],
        string='Type', required=True, default='garage',
    )
    adresse = fields.Char(string='Adresse')
    ville = fields.Char(string='Ville')
    telephone = fields.Char(string='Téléphone')
    mobile = fields.Char(string='Mobile')
    email = fields.Char(string='Email')
    site_web = fields.Char(string='Site Web')
    contact_principal = fields.Char(string='Contact Principal')
    notes = fields.Html(string='Notes')
    active = fields.Boolean(default=True)

    entretien_count = fields.Integer(
        string='Nb Entretiens',
        compute='_compute_counts',
    )
    assurance_count = fields.Integer(
        string='Nb Assurances',
        compute='_compute_counts',
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', '/') == '/':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'parc.fournisseur.sequence'
                ) or '/'
        return super().create(vals_list)

    @api.depends()
    def _compute_counts(self):
        for rec in self:
            rec.entretien_count = self.env['parc.entretien'].search_count(
                [('fournisseur_id', '=', rec.id)]
            )
            rec.assurance_count = self.env['parc.assurance'].search_count(
                [('fournisseur_id', '=', rec.id)]
            )

    def action_view_entretiens(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Entretiens',
            'res_model': 'parc.entretien',
            'view_mode': 'tree,form',
            'domain': [('fournisseur_id', '=', self.id)],
            'context': {'default_fournisseur_id': self.id},
        }

    def action_view_assurances(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Assurances',
            'res_model': 'parc.assurance',
            'view_mode': 'tree,form',
            'domain': [('fournisseur_id', '=', self.id)],
            'context': {'default_fournisseur_id': self.id},
        }
