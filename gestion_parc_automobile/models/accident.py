# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class ParcSinistre(models.Model):
    _name = 'parc.sinistre'
    _description = 'Sinistre / Incident'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_sinistre desc'

    name = fields.Char(
        string='Référence', copy=False, readonly=True, default='/',
    )
    vehicule_id = fields.Many2one(
        'parc.vehicule', string='Véhicule', required=True,
        tracking=True, ondelete='restrict',
    )
    chauffeur_id = fields.Many2one(
        'parc.chauffeur', string='Chauffeur Impliqué',
    )
    date_sinistre = fields.Date(
        string='Date du Sinistre', required=True, tracking=True,
    )
    lieu_sinistre = fields.Char(string='Lieu du Sinistre', required=True)
    type_sinistre = fields.Selection(
        [
            ('accident', 'Accident de la Route'),
            ('vol', 'Vol'),
            ('vandalisme', 'Vandalisme'),
            ('incendie', 'Incendie'),
            ('inondation', 'Inondation'),
            ('autre', 'Autre'),
        ],
        string='Type de Sinistre', required=True, tracking=True,
    )
    description = fields.Text(string='Description', required=True)
    gravite = fields.Selection(
        [
            ('mineur', 'Mineur'),
            ('majeur', 'Majeur'),
            ('perte_totale', 'Perte Totale'),
        ],
        string='Gravité', required=True, tracking=True,
    )
    tiers_impliques = fields.Boolean(
        string='Tiers Impliqués', default=False,
    )
    nombre_blesses = fields.Integer(string='Nombre de Blessés', default=0)
    cout_reparation = fields.Float(string='Coût de Réparation (FCFA)')
    montant_indemnisation = fields.Float(
        string='Montant Indemnisation Assurance (FCFA)',
    )
    solde_a_charge = fields.Float(
        string='Solde à Charge Entreprise (FCFA)',
        compute='_compute_solde', store=True,
    )
    assurance_id = fields.Many2one(
        'parc.assurance', string='Assurance Concernée',
    )
    numero_declaration = fields.Char(string='N° Déclaration')
    date_declaration = fields.Date(string='Date de Déclaration')
    etat = fields.Selection(
        [
            ('declare', 'Déclaré'),
            ('en_cours', 'En Cours de Traitement'),
            ('indemnise', 'Indemnisé'),
            ('clos', 'Clos'),
            ('sans_suite', 'Sans Suite'),
        ],
        string='État', default='declare', tracking=True,
    )
    observations = fields.Text(string='Observations')
    active = fields.Boolean(default=True)

    # ─── CRUD ─────────────────────────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code(
                        'parc.sinistre.sequence'
                    ) or '/'
                )
        return super().create(vals_list)

    # ─── Méthodes calculées ───────────────────────────────────────────────────
    @api.depends('cout_reparation', 'montant_indemnisation')
    def _compute_solde(self):
        for rec in self:
            solde = rec.cout_reparation - rec.montant_indemnisation
            rec.solde_a_charge = max(solde, 0.0)

    # ─── Boutons d'action ─────────────────────────────────────────────────────
    def action_en_cours(self):
        self.ensure_one()
        self.etat = 'en_cours'

    def action_indemniser(self):
        self.ensure_one()
        self.etat = 'indemnise'

    def action_clore(self):
        self.ensure_one()
        self.etat = 'clos'
