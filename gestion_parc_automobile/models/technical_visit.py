# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ParcVisiteTechnique(models.Model):
    _name = 'parc.visite.technique'
    _description = 'Visite Technique de Véhicule'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_prochaine_visite'

    name = fields.Char(
        string='Référence', copy=False, readonly=True, default='/',
    )
    vehicule_id = fields.Many2one(
        'parc.vehicule', string='Véhicule', required=True,
        tracking=True, ondelete='restrict',
    )
    date_visite = fields.Date(
        string='Date de Visite', required=True, tracking=True,
    )
    date_prochaine_visite = fields.Date(
        string='Prochaine Visite Prévue', tracking=True,
    )
    organisme_controle = fields.Char(
        string='Organisme de Contrôle', required=True,
    )
    numero_rapport = fields.Char(string='N° Rapport')
    resultat = fields.Selection(
        [
            ('favorable', 'Favorable'),
            ('defavorable', 'Défavorable'),
            ('avec_reserves', 'Favorable avec Réserves'),
        ],
        string='Résultat', tracking=True,
    )
    etat = fields.Selection(
        [
            ('planifiee', 'Planifiée'),
            ('realisee', 'Réalisée'),
            ('en_retard', 'En Retard'),
        ],
        string='État', default='planifiee',
        compute='_compute_etat', store=True, tracking=True,
    )
    cout = fields.Float(string='Coût (FCFA)')
    observations = fields.Text(string='Observations')
    active = fields.Boolean(default=True)

    jours_avant_echeance = fields.Integer(
        string='Jours avant échéance',
        compute='_compute_echeance_info', store=True,
    )
    en_retard = fields.Boolean(
        string='En Retard',
        compute='_compute_echeance_info', store=True,
    )

    # ─── CRUD ─────────────────────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code(
                        'parc.visite.technique.sequence'
                    ) or '/'
                )
        return super().create(vals_list)

    # ─── Méthodes calculées ───────────────────────────────────────────────────
    @api.depends('resultat', 'date_prochaine_visite')
    def _compute_etat(self):
        today = fields.Date.today()
        for rec in self:
            if rec.resultat:
                rec.etat = 'realisee'
            elif rec.date_prochaine_visite and rec.date_prochaine_visite < today:
                rec.etat = 'en_retard'
            else:
                rec.etat = 'planifiee'

    @api.depends('date_prochaine_visite')
    def _compute_echeance_info(self):
        today = fields.Date.today()
        for rec in self:
            if rec.date_prochaine_visite:
                delta = (rec.date_prochaine_visite - today).days
                rec.jours_avant_echeance = delta
                rec.en_retard = delta < 0
            else:
                rec.jours_avant_echeance = 0
                rec.en_retard = False
