# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ParcAffectation(models.Model):
    _name = 'parc.affectation'
    _description = 'Affectation de Véhicule'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_debut desc'

    name = fields.Char(
        string='Référence', copy=False, readonly=True, default='/',
    )
    vehicule_id = fields.Many2one(
        'parc.vehicule', string='Véhicule', required=True,
        tracking=True, ondelete='restrict',
    )
    chauffeur_id = fields.Many2one(
        'parc.chauffeur', string='Chauffeur', tracking=True,
        ondelete='restrict',
    )
    direction_id = fields.Many2one(
        'parc.direction', string='Service / Direction', tracking=True,
    )
    type_affectation = fields.Selection(
        [
            ('chauffeur', 'Chauffeur'),
            ('service', 'Service'),
            ('mission', 'Mission'),
        ],
        string='Type d\'Affectation', required=True,
        default='chauffeur', tracking=True,
    )
    date_debut = fields.Date(
        string='Date de Début', required=True, tracking=True,
    )
    date_fin = fields.Date(string='Date de Fin')
    motif = fields.Char(string='Motif')
    etat = fields.Selection(
        [
            ('en_cours', 'En Cours'),
            ('terminee', 'Terminée'),
            ('annulee', 'Annulée'),
        ],
        string='État', default='en_cours', tracking=True,
    )
    kilometrage_depart = fields.Float(string='Kilométrage Départ (km)')
    kilometrage_retour = fields.Float(string='Kilométrage Retour (km)')
    distance_parcourue = fields.Float(
        string='Distance Parcourue (km)',
        compute='_compute_distance', store=True,
    )
    observations = fields.Text(string='Observations')

    # ─── CRUD ─────────────────────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code(
                        'parc.affectation.sequence'
                    ) or '/'
                )
        records = super().create(vals_list)
        for rec in records:
            if rec.etat == 'en_cours' and rec.vehicule_id:
                rec.vehicule_id.etat = 'affecte'
        return records

    def write(self, vals):
        res = super().write(vals)
        if 'etat' in vals and vals['etat'] in ('terminee', 'annulee'):
            for rec in self:
                # Remettre le véhicule disponible s'il n'a plus d'affectation active
                autres = rec.vehicule_id.affectation_ids.filtered(
                    lambda a: a.id != rec.id and a.etat == 'en_cours'
                )
                if not autres:
                    rec.vehicule_id.etat = 'disponible'
        return res

    # ─── Méthodes calculées ───────────────────────────────────────────────────
    @api.depends('kilometrage_depart', 'kilometrage_retour')
    def _compute_distance(self):
        for rec in self:
            if rec.kilometrage_retour and rec.kilometrage_depart:
                rec.distance_parcourue = (
                    rec.kilometrage_retour - rec.kilometrage_depart
                )
            else:
                rec.distance_parcourue = 0.0

    # ─── Contraintes métier ───────────────────────────────────────────────────
    @api.constrains('type_affectation', 'chauffeur_id', 'direction_id')
    def _check_affectation(self):
        for rec in self:
            if rec.type_affectation == 'chauffeur' and not rec.chauffeur_id:
                raise ValidationError(
                    _('Un chauffeur est obligatoire pour une affectation de type "Chauffeur".')
                )
            if rec.type_affectation == 'service' and not rec.direction_id:
                raise ValidationError(
                    _('Une direction est obligatoire pour une affectation de type "Service".')
                )

    @api.constrains('date_debut', 'date_fin')
    def _check_dates(self):
        for rec in self:
            if rec.date_fin and rec.date_debut and rec.date_fin < rec.date_debut:
                raise ValidationError(
                    _('La date de fin ne peut pas être antérieure à la date de début.')
                )

    # ─── Boutons d'action ─────────────────────────────────────────────────────
    def action_terminer(self):
        self.ensure_one()
        self.etat = 'terminee'

    def action_annuler(self):
        self.ensure_one()
        self.etat = 'annulee'
