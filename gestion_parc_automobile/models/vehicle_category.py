# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ParcCategorieVehicule(models.Model):
    _name = 'parc.categorie.vehicule'
    _description = 'Catégorie de Véhicule'
    _order = 'name'

    name = fields.Char(string='Catégorie', required=True)
    code = fields.Char(string='Code')
    description = fields.Text(string='Description')
    active = fields.Boolean(default=True, string='Actif')
    vehicule_count = fields.Integer(
        string='Nb Véhicules',
        compute='_compute_vehicule_count',
    )

    @api.depends()
    def _compute_vehicule_count(self):
        for rec in self:
            rec.vehicule_count = self.env['parc.vehicule'].search_count(
                [('categorie_id', '=', rec.id)]
            )

    def action_view_vehicules(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Véhicules',
            'res_model': 'parc.vehicule',
            'view_mode': 'tree,form',
            'domain': [('categorie_id', '=', self.id)],
            'context': {'default_categorie_id': self.id},
        }
