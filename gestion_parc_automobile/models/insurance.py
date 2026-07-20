# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ParcAssurance(models.Model):
    _name = 'parc.assurance'
    _description = 'Assurance de Véhicule'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_expiration'

    name = fields.Char(
        string='Référence', copy=False, readonly=True, default='/',
    )
    vehicule_id = fields.Many2one(
        'parc.vehicule', string='Véhicule', required=True,
        tracking=True, ondelete='restrict',
    )
    compagnie_assurance = fields.Char(
        string="Compagnie d'Assurance", required=True,
    )
    fournisseur_id = fields.Many2one(
        'parc.fournisseur', string='Fournisseur (Assureur)',
    )
    numero_police = fields.Char(
        string='N° Police', required=True, copy=False,
    )
    type_assurance = fields.Selection(
        [
            ('tiers', 'Responsabilité Civile (Tiers)'),
            ('tiers_etendu', 'Tiers Étendu'),
            ('tous_risques', 'Tous Risques'),
        ],
        string="Type d'Assurance", required=True,
        default='tiers', tracking=True,
    )
    date_debut = fields.Date(string='Date de Début', required=True)
    date_expiration = fields.Date(
        string="Date d'Expiration", required=True, tracking=True,
    )
    prime_annuelle = fields.Float(
        string='Prime Annuelle (FCFA)', required=True,
    )
    prime_mensuelle = fields.Float(
        string='Prime Mensuelle (FCFA)',
        compute='_compute_prime_mensuelle', store=True,
    )
    franchise = fields.Float(string='Franchise (FCFA)')
    garanties = fields.Text(string='Garanties Couvertes')
    etat = fields.Selection(
        [
            ('active', 'Active'),
            ('expiree', 'Expirée'),
            ('resiliee', 'Résiliée'),
            ('suspendue', 'Suspendue'),
        ],
        string='État', default='active',
        compute='_compute_etat', store=True, tracking=True,
    )
    agent_contact = fields.Char(string='Agent de Contact')
    telephone_agent = fields.Char(string='Téléphone Agent')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(default=True)

    # Alertes
    jours_avant_expiration = fields.Integer(
        string='Jours avant expiration',
        compute='_compute_expiration_info', store=True,
    )
    est_proche_expiration = fields.Boolean(
        string='Proche expiration (≤ 30 j)',
        compute='_compute_expiration_info', store=True,
    )

    # ─── Contraintes SQL ──────────────────────────────────────────────────────
    _sql_constraints = [
        (
            'unique_police',
            'UNIQUE(numero_police)',
            'Ce numéro de police existe déjà !',
        ),
    ]

    # ─── CRUD ─────────────────────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code(
                        'parc.assurance.sequence'
                    ) or '/'
                )
        return super().create(vals_list)

    # ─── Méthodes calculées ───────────────────────────────────────────────────
    @api.depends('prime_annuelle')
    def _compute_prime_mensuelle(self):
        for rec in self:
            rec.prime_mensuelle = (
                rec.prime_annuelle / 12 if rec.prime_annuelle else 0.0
            )

    @api.depends('date_expiration')
    def _compute_etat(self):
        today = fields.Date.today()
        for rec in self:
            # Conserver les états manuels (résiliée / suspendue)
            origin_etat = rec._origin.etat if rec._origin else None
            if origin_etat in ('resiliee', 'suspendue'):
                rec.etat = origin_etat
                continue
            if rec.date_expiration and rec.date_expiration < today:
                rec.etat = 'expiree'
            else:
                rec.etat = 'active'

    @api.depends('date_expiration')
    def _compute_expiration_info(self):
        today = fields.Date.today()
        for rec in self:
            if rec.date_expiration:
                delta = (rec.date_expiration - today).days
                rec.jours_avant_expiration = delta
                rec.est_proche_expiration = 0 <= delta <= 30
            else:
                rec.jours_avant_expiration = 0
                rec.est_proche_expiration = False

    # ─── Contraintes ──────────────────────────────────────────────────────────
    @api.constrains('date_debut', 'date_expiration')
    def _check_dates(self):
        for rec in self:
            if rec.date_expiration and rec.date_debut:
                if rec.date_expiration <= rec.date_debut:
                    raise ValidationError(
                        _('La date d\'expiration doit être postérieure à la date de début.')
                    )
