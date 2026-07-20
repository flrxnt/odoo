# -*- coding: utf-8 -*-
from datetime import date
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ParcChauffeur(models.Model):
    _name = 'parc.chauffeur'
    _description = 'Chauffeur'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    # ─── Identité ─────────────────────────────────────────────────────────────
    name = fields.Char(string='Nom & Prénom', required=True, tracking=True)
    reference = fields.Char(
        string='Référence', copy=False, readonly=True, default='/',
    )
    matricule_employe = fields.Char(string='Matricule Employé')
    date_naissance = fields.Date(string='Date de Naissance')
    lieu_naissance = fields.Char(string='Lieu de Naissance')
    nationalite = fields.Char(string='Nationalité', default='Sénégalaise')
    cin = fields.Char(string='N° CIN')

    # ─── Contact ──────────────────────────────────────────────────────────────
    adresse = fields.Char(string='Adresse')
    ville = fields.Char(string='Ville')
    telephone = fields.Char(string='Téléphone')
    mobile = fields.Char(string='Mobile')
    email = fields.Char(string='Email')

    # ─── Permis de conduire ───────────────────────────────────────────────────
    numero_permis = fields.Char(
        string='N° Permis de Conduire', required=True, copy=False,
    )
    categorie_permis = fields.Selection(
        [
            ('A', 'A – Motocycles'),
            ('B', 'B – Véhicules légers'),
            ('C', 'C – Poids lourds'),
            ('D', 'D – Transport voyageurs'),
            ('E', 'E – Remorques'),
            ('BC', 'BC'),
            ('BE', 'BE'),
            ('CE', 'CE'),
            ('DE', 'DE'),
        ],
        string='Catégorie Permis',
    )
    date_obtention_permis = fields.Date(string="Date d'Obtention")
    date_expiration_permis = fields.Date(
        string="Date d'Expiration Permis", tracking=True,
    )

    # ─── État & Affectation ───────────────────────────────────────────────────
    etat = fields.Selection(
        [
            ('actif', 'Actif'),
            ('inactif', 'Inactif'),
            ('suspendu', 'Suspendu'),
        ],
        string='État', default='actif', tracking=True,
    )
    direction_id = fields.Many2one(
        'parc.direction', string='Direction / Service',
    )
    photo = fields.Binary(string='Photo', attachment=True)
    active = fields.Boolean(default=True)
    notes = fields.Html(string='Notes')

    # ─── Relations ────────────────────────────────────────────────────────────
    affectation_ids = fields.One2many(
        'parc.affectation', 'chauffeur_id', string='Affectations',
    )
    sinistre_ids = fields.One2many(
        'parc.sinistre', 'chauffeur_id', string='Sinistres',
    )
    consommation_ids = fields.One2many(
        'parc.consommation', 'chauffeur_id', string='Consommations Carburant',
    )

    # ─── Champs calculés ──────────────────────────────────────────────────────
    vehicule_actuel_id = fields.Many2one(
        'parc.vehicule', string='Véhicule Actuel',
        compute='_compute_vehicule_actuel', store=False,
    )
    affectation_count = fields.Integer(
        string='Nb Affectations', compute='_compute_counts',
    )
    sinistre_count = fields.Integer(
        string='Nb Sinistres', compute='_compute_counts',
    )

    def action_view_affectations(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Affectations',
            'res_model': 'parc.affectation',
            'view_mode': 'tree,form',
            'domain': [('chauffeur_id', '=', self.id)],
            'context': {'default_chauffeur_id': self.id},
        }

    def action_view_sinistres(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Sinistres',
            'res_model': 'parc.sinistre',
            'view_mode': 'tree,form',
            'domain': [('chauffeur_id', '=', self.id)],
            'context': {'default_chauffeur_id': self.id},
        }
    permis_expire = fields.Boolean(
        string='Permis Expiré', compute='_compute_permis_status', store=True,
    )
    jours_avant_expiration_permis = fields.Integer(
        string='Jours avant expiration permis',
        compute='_compute_permis_status', store=True,
    )

    # ─── Contraintes SQL ──────────────────────────────────────────────────────
    _sql_constraints = [
        (
            'unique_permis',
            'UNIQUE(numero_permis)',
            'Ce numéro de permis de conduire existe déjà !',
        ),
    ]

    # ─── CRUD ─────────────────────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', '/') == '/':
                vals['reference'] = (
                    self.env['ir.sequence'].next_by_code(
                        'parc.chauffeur.sequence'
                    ) or '/'
                )
        return super().create(vals_list)

    # ─── Méthodes calculées ───────────────────────────────────────────────────
    @api.depends('affectation_ids', 'affectation_ids.etat',
                 'affectation_ids.vehicule_id')
    def _compute_vehicule_actuel(self):
        for rec in self:
            aff = rec.affectation_ids.filtered(
                lambda a: a.etat == 'en_cours' and a.vehicule_id
            )
            rec.vehicule_actuel_id = aff[:1].vehicule_id if aff else False

    @api.depends('affectation_ids', 'sinistre_ids')
    def _compute_counts(self):
        for rec in self:
            rec.affectation_count = len(rec.affectation_ids)
            rec.sinistre_count = len(rec.sinistre_ids)

    @api.depends('date_expiration_permis')
    def _compute_permis_status(self):
        today = fields.Date.today()
        for rec in self:
            if rec.date_expiration_permis:
                delta = (rec.date_expiration_permis - today).days
                rec.jours_avant_expiration_permis = delta
                rec.permis_expire = delta < 0
            else:
                rec.jours_avant_expiration_permis = 0
                rec.permis_expire = False
