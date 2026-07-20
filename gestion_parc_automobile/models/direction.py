# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ParcDirection(models.Model):
    _name = 'parc.direction'
    _description = 'Direction / Service'
    _order = 'name'

    name = fields.Char(string='Direction / Service', required=True)
    code = fields.Char(string='Code')
    responsable_id = fields.Many2one(
        'res.users', string='Responsable'
    )
    telephone = fields.Char(string='Téléphone')
    email = fields.Char(string='Email')
    active = fields.Boolean(default=True)
    vehicule_count = fields.Integer(
        string='Nb Véhicules',
        compute='_compute_counts',
    )
    chauffeur_count = fields.Integer(
        string='Nb Chauffeurs',
        compute='_compute_counts',
    )

    @api.depends()
    def _compute_counts(self):
        for rec in self:
            rec.vehicule_count = self.env['parc.vehicule'].search_count(
                [('direction_id', '=', rec.id)]
            )
            rec.chauffeur_count = self.env['parc.chauffeur'].search_count(
                [('direction_id', '=', rec.id)]
            )

    def action_view_vehicules(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Véhicules',
            'res_model': 'parc.vehicule',
            'view_mode': 'tree,form',
            'domain': [('direction_id', '=', self.id)],
            'context': {'default_direction_id': self.id},
        }

    def action_view_chauffeurs(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Chauffeurs',
            'res_model': 'parc.chauffeur',
            'view_mode': 'tree,form',
            'domain': [('direction_id', '=', self.id)],
            'context': {'default_direction_id': self.id},
        }
