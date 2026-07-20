# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ParcConsommation(models.Model):
    _name = 'parc.consommation'
    _description = 'Consommation de Carburant'
    _order = 'date_consommation desc'

    name = fields.Char(
        string='Référence', copy=False, readonly=True, default='/',
    )
    vehicule_id = fields.Many2one(
        'parc.vehicule', string='Véhicule', required=True,
        tracking=True, ondelete='restrict',
    )
    chauffeur_id = fields.Many2one(
        'parc.chauffeur', string='Chauffeur',
    )
    date_consommation = fields.Date(
        string='Date', required=True,
        default=fields.Date.today,
    )
    type_carburant = fields.Selection(
        [
            ('diesel', 'Diesel'),
            ('essence', 'Essence'),
            ('essence_sp', 'Essence Sans Plomb'),
            ('gpl', 'GPL'),
            ('electrique', 'Électrique'),
            ('hybride', 'Hybride'),
        ],
        string='Type de Carburant', required=True, default='diesel',
    )
    volume_litres = fields.Float(string='Volume (L)', required=True)
    prix_litre = fields.Float(string='Prix / Litre (FCFA)', required=True)
    cout_total = fields.Float(
        string='Coût Total (FCFA)',
        compute='_compute_cout', store=True,
    )
    kilometrage_avant = fields.Float(string='Kilométrage Avant (km)')
    kilometrage_apres = fields.Float(string='Kilométrage Après (km)')
    distance_parcourue = fields.Float(
        string='Distance Parcourue (km)',
        compute='_compute_distance', store=True,
    )
    consommation_aux_100 = fields.Float(
        string='Consommation / 100 km (L)',
        compute='_compute_conso_100', store=True,
    )
    station = fields.Char(string='Station Service')
    fournisseur_id = fields.Many2one(
        'parc.fournisseur', string='Fournisseur Carburant',
    )
    numero_bon = fields.Char(string='N° Bon de Carburant')
    notes = fields.Text(string='Notes')

    # ─── CRUD ─────────────────────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code(
                        'parc.consommation.sequence'
                    ) or '/'
                )
        records = super().create(vals_list)
        for rec in records:
            if rec.kilometrage_apres and rec.vehicule_id:
                rec.vehicule_id.kilometrage_actuel = max(
                    rec.vehicule_id.kilometrage_actuel,
                    rec.kilometrage_apres,
                )
        return records

    # ─── Méthodes calculées ───────────────────────────────────────────────────
    @api.depends('volume_litres', 'prix_litre')
    def _compute_cout(self):
        for rec in self:
            rec.cout_total = rec.volume_litres * rec.prix_litre

    @api.depends('kilometrage_avant', 'kilometrage_apres')
    def _compute_distance(self):
        for rec in self:
            if rec.kilometrage_apres and rec.kilometrage_avant:
                rec.distance_parcourue = (
                    rec.kilometrage_apres - rec.kilometrage_avant
                )
            else:
                rec.distance_parcourue = 0.0

    @api.depends('volume_litres', 'distance_parcourue')
    def _compute_conso_100(self):
        for rec in self:
            if rec.distance_parcourue > 0:
                rec.consommation_aux_100 = (
                    rec.volume_litres / rec.distance_parcourue * 100
                )
            else:
                rec.consommation_aux_100 = 0.0

    # ─── Contraintes ──────────────────────────────────────────────────────────
    @api.constrains('volume_litres', 'prix_litre')
    def _check_values(self):
        for rec in self:
            if rec.volume_litres <= 0:
                raise ValidationError(
                    _('Le volume en litres doit être supérieur à zéro.')
                )
            if rec.prix_litre <= 0:
                raise ValidationError(
                    _('Le prix au litre doit être supérieur à zéro.')
                )
