# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ParcVehicule(models.Model):
    _name = 'parc.vehicule'
    _description = 'Véhicule du Parc Automobile'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    # ─── Identification ───────────────────────────────────────────────────────
    name = fields.Char(
        string='Immatriculation', required=True,
        tracking=True, copy=False,
    )
    reference = fields.Char(
        string='Référence', copy=False, readonly=True, default='/',
    )
    marque = fields.Char(string='Marque', required=True, tracking=True)
    modele = fields.Char(string='Modèle', required=True)
    annee_fabrication = fields.Integer(string='Année de Fabrication')
    couleur = fields.Char(string='Couleur')
    type_carburant = fields.Selection(
        [
            ('diesel', 'Diesel'),
            ('essence', 'Essence'),
            ('essence_sp', 'Essence Sans Plomb'),
            ('gpl', 'GPL'),
            ('electrique', 'Électrique'),
            ('hybride', 'Hybride'),
        ],
        string='Type de Carburant', default='diesel',
    )
    puissance_cv = fields.Float(string='Puissance (CV)')
    nombre_places = fields.Integer(string='Nombre de Places', default=5)
    numero_chassis = fields.Char(string='N° Châssis', copy=False)
    numero_carte_grise = fields.Char(string='N° Carte Grise')

    # ─── Classification ───────────────────────────────────────────────────────
    categorie_id = fields.Many2one(
        'parc.categorie.vehicule', string='Catégorie',
    )
    direction_id = fields.Many2one(
        'parc.direction', string='Direction / Service', tracking=True,
    )

    # ─── Acquisition ──────────────────────────────────────────────────────────
    date_acquisition = fields.Date(string="Date d'Acquisition")
    date_mise_en_service = fields.Date(string='Date de Mise en Service')
    valeur_acquisition = fields.Float(
        string="Valeur d'Acquisition (FCFA)",
    )

    # ─── État & Kilométrage ───────────────────────────────────────────────────
    kilometrage_actuel = fields.Float(
        string='Kilométrage Actuel (km)', tracking=True,
    )
    etat = fields.Selection(
        [
            ('disponible', 'Disponible'),
            ('affecte', 'Affecté'),
            ('en_entretien', 'En Entretien'),
            ('hors_service', 'Hors Service'),
            ('reforme', 'Réformé'),
        ],
        string='État', default='disponible',
        tracking=True, required=True,
    )

    # ─── Médias ───────────────────────────────────────────────────────────────
    image = fields.Binary(string='Photo', attachment=True)
    notes = fields.Html(string='Notes')
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        'res.company', string='Société',
        default=lambda self: self.env.company,
    )

    # ─── Relations ────────────────────────────────────────────────────────────
    affectation_ids = fields.One2many(
        'parc.affectation', 'vehicule_id', string='Affectations',
    )
    entretien_ids = fields.One2many(
        'parc.entretien', 'vehicule_id', string='Entretiens',
    )
    consommation_ids = fields.One2many(
        'parc.consommation', 'vehicule_id', string='Consommations',
    )
    assurance_ids = fields.One2many(
        'parc.assurance', 'vehicule_id', string='Assurances',
    )
    visite_technique_ids = fields.One2many(
        'parc.visite.technique', 'vehicule_id', string='Visites Techniques',
    )
    sinistre_ids = fields.One2many(
        'parc.sinistre', 'vehicule_id', string='Sinistres',
    )

    # ─── Champs calculés – compteurs ──────────────────────────────────────────
    chauffeur_actuel_id = fields.Many2one(
        'parc.chauffeur', string='Chauffeur Actuel',
        compute='_compute_chauffeur_actuel', store=False,
    )
    affectation_count = fields.Integer(
        string='Nb Affectations', compute='_compute_counts',
    )
    entretien_count = fields.Integer(
        string='Nb Entretiens', compute='_compute_counts',
    )
    consommation_count = fields.Integer(
        string='Nb Consommations', compute='_compute_counts',
    )
    assurance_count = fields.Integer(
        string='Nb Assurances', compute='_compute_counts',
    )
    visite_technique_count = fields.Integer(
        string='Nb Visites Techniques', compute='_compute_counts',
    )
    sinistre_count = fields.Integer(
        string='Nb Sinistres', compute='_compute_counts',
    )

    # ─── Champs calculés – coûts ──────────────────────────────────────────────
    cout_total_entretiens = fields.Float(
        string='Coût Entretiens (FCFA)',
        compute='_compute_couts', store=True,
    )
    cout_total_carburant = fields.Float(
        string='Coût Carburant (FCFA)',
        compute='_compute_couts', store=True,
    )
    cout_total_assurances = fields.Float(
        string='Coût Assurances (FCFA)',
        compute='_compute_couts', store=True,
    )
    cout_total_global = fields.Float(
        string='Coût Total (FCFA)',
        compute='_compute_couts', store=True,
    )

    # ─── Champs calculés – alertes ────────────────────────────────────────────
    assurance_active_id = fields.Many2one(
        'parc.assurance', string='Assurance Active',
        compute='_compute_assurance_active', store=False,
    )
    prochaine_visite_date = fields.Date(
        string='Prochaine Visite Technique',
        compute='_compute_prochaine_visite', store=False,
    )

    # ─── Contraintes SQL ──────────────────────────────────────────────────────
    _sql_constraints = [
        (
            'unique_immatriculation',
            'UNIQUE(name)',
            'Cette immatriculation existe déjà !',
        ),
    ]

    # ─── CRUD ─────────────────────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', '/') == '/':
                vals['reference'] = (
                    self.env['ir.sequence'].next_by_code(
                        'parc.vehicule.sequence'
                    ) or '/'
                )
        return super().create(vals_list)

    # ─── Méthodes calculées ───────────────────────────────────────────────────
    @api.depends('affectation_ids', 'affectation_ids.etat',
                 'affectation_ids.chauffeur_id')
    def _compute_chauffeur_actuel(self):
        for rec in self:
            aff = rec.affectation_ids.filtered(
                lambda a: a.etat == 'en_cours' and a.chauffeur_id
            )
            rec.chauffeur_actuel_id = aff[:1].chauffeur_id if aff else False

    @api.depends(
        'affectation_ids', 'entretien_ids', 'consommation_ids',
        'assurance_ids', 'visite_technique_ids', 'sinistre_ids',
    )
    def _compute_counts(self):
        for rec in self:
            rec.affectation_count = len(rec.affectation_ids)
            rec.entretien_count = len(rec.entretien_ids)
            rec.consommation_count = len(rec.consommation_ids)
            rec.assurance_count = len(rec.assurance_ids)
            rec.visite_technique_count = len(rec.visite_technique_ids)
            rec.sinistre_count = len(rec.sinistre_ids)

    @api.depends(
        'entretien_ids.cout_total',
        'consommation_ids.cout_total',
        'assurance_ids.prime_annuelle',
    )
    def _compute_couts(self):
        for rec in self:
            rec.cout_total_entretiens = sum(
                rec.entretien_ids.mapped('cout_total')
            )
            rec.cout_total_carburant = sum(
                rec.consommation_ids.mapped('cout_total')
            )
            rec.cout_total_assurances = sum(
                rec.assurance_ids.mapped('prime_annuelle')
            )
            rec.cout_total_global = (
                rec.cout_total_entretiens
                + rec.cout_total_carburant
                + rec.cout_total_assurances
            )

    @api.depends('assurance_ids', 'assurance_ids.etat')
    def _compute_assurance_active(self):
        for rec in self:
            assurances = rec.assurance_ids.filtered(
                lambda a: a.etat == 'active'
            )
            rec.assurance_active_id = assurances[:1] if assurances else False

    @api.depends(
        'visite_technique_ids', 'visite_technique_ids.date_prochaine_visite'
    )
    def _compute_prochaine_visite(self):
        today = fields.Date.today()
        for rec in self:
            visites = rec.visite_technique_ids.filtered(
                lambda v: v.date_prochaine_visite and
                v.date_prochaine_visite >= today
            ).sorted('date_prochaine_visite')
            rec.prochaine_visite_date = (
                visites[0].date_prochaine_visite if visites else False
            )

    # ─── Actions smart buttons ────────────────────────────────────────────────
    def action_view_affectations(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Affectations',
            'res_model': 'parc.affectation',
            'view_mode': 'list,form',
            'domain': [('vehicule_id', '=', self.id)],
            'context': {'default_vehicule_id': self.id},
        }

    def action_view_entretiens(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Entretiens',
            'res_model': 'parc.entretien',
            'view_mode': 'list,form',
            'domain': [('vehicule_id', '=', self.id)],
            'context': {'default_vehicule_id': self.id},
        }

    def action_view_assurances(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Assurances',
            'res_model': 'parc.assurance',
            'view_mode': 'tree,form',
            'domain': [('vehicule_id', '=', self.id)],
            'context': {'default_vehicule_id': self.id},
        }

    def action_view_consommations(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Consommations Carburant',
            'res_model': 'parc.consommation',
            'view_mode': 'tree,form',
            'domain': [('vehicule_id', '=', self.id)],
            'context': {'default_vehicule_id': self.id},
        }

    def action_view_visites(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Visites Techniques',
            'res_model': 'parc.visite.technique',
            'view_mode': 'tree,form',
            'domain': [('vehicule_id', '=', self.id)],
            'context': {'default_vehicule_id': self.id},
        }

    def action_view_sinistres(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Sinistres',
            'res_model': 'parc.sinistre',
            'view_mode': 'tree,form',
            'domain': [('vehicule_id', '=', self.id)],
            'context': {'default_vehicule_id': self.id},
        }
